/* Runs the real main.c on the PC against simulated pins, RF pulses and time.
 * Time advances 1 ms per main loop. A scenario is a pin/remote function of
 * time; the result is the list of times at which the relay switched ON. */
#include <setjmp.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "board.h"
#include "config.h"
#include "rf_capture.h"
#include "storage.h"
#include "system_time.h"
#include "watchdog.h"
#include "ch32fun.h"

int fw_main(void);

#define CODE_A 0x00A53C7Du
#define CODE_B 0x00123456u
#define MAX_FIRES 64

typedef struct {
    bool (*manual)(uint32_t t);
    bool (*learn)(uint32_t t);
    uint32_t (*remote)(uint32_t t); /* code on air, 0 = silent */
    uint32_t end_ms;
    uint32_t start_offset;
} scenario_t;

static const scenario_t *g_s;
static jmp_buf g_done;
static uint32_t g_t;
static bool g_relay_on;
static uint32_t g_fire[MAX_FIRES];
static int g_fires;
static uint32_t g_on_ms;
static int g_failed;

/* RF transmitter: 350 us unit, sync + 24 bits, queued as edges. A whole 44 ms
 * frame is delivered when it starts, so RF times here are up to 44 ms early. */
static rf_pulse_t g_q[128];
static int g_qh, g_qn;
static uint32_t g_air_us;

static bool never(uint32_t t) { (void)t; return false; }
static uint32_t silent(uint32_t t) { (void)t; return 0u; }

static void push(bool level_after, uint32_t us)
{
    if (g_qn < 128) {
        g_q[(g_qh + g_qn) % 128].duration_ticks = (uint16_t)(us * 6u);
        g_q[(g_qh + g_qn) % 128].level_after_edge = level_after;
        ++g_qn;
    }
}

static void radio(void)
{
    uint32_t code = g_s->remote(g_t);
    int b;
    if (code == 0u) { g_air_us = 0u; return; }
    if (g_air_us >= 1000u) { g_air_us -= 1000u; return; }
    push(false, 350u); push(true, 10850u);
    for (b = 23; b >= 0; --b) {
        bool one = ((code >> (unsigned)b) & 1u) != 0u;
        push(false, one ? 1050u : 350u);
        push(true, one ? 350u : 1050u);
    }
    g_air_us += 44000u;
}

void SystemInit(void) {}
void board_init(void) {}
bool board_learn_pressed(void) { return g_s->learn(g_t); }
bool board_manual_pressed(void) { return g_s->manual(g_t); }
bool board_rf_level(void) { return false; }
void board_status_led_set(bool a) { (void)a; }
void board_relay_set(bool a)
{
    if (a && !g_relay_on && (g_fires < MAX_FIRES)) { g_fire[g_fires++] = g_t; }
    g_relay_on = a;
}
void system_time_init(void) {}
uint32_t system_time_ms(void) { return g_t + g_s->start_offset; }
bool time_reached(uint32_t n, uint32_t d) { return (int32_t)(n - d) >= 0; }
void rf_capture_init(void) {}
bool rf_capture_take_overflow(void) { return false; }
bool rf_capture_pop(rf_pulse_t *p)
{
    if (g_qn == 0) { return false; }
    *p = g_q[g_qh];
    g_qh = (g_qh + 1) % 128;
    --g_qn;
    return true;
}
void storage_load(storage_record_t *r)
{
    storage_defaults(r);
    (void)storage_add_remote(r, CODE_A);
}
bool storage_commit(storage_record_t *r) { (void)r; return true; }
void watchdog_init(void) {}
void watchdog_feed(void)
{
    if (g_relay_on) { ++g_on_ms; }
    if (++g_t >= g_s->end_ms) { longjmp(g_done, 1); }
    radio();
}

static void run(const char *name, const scenario_t *s, int want,
                uint32_t first_min, uint32_t first_max)
{
    bool ok;
    int i;
    g_s = s; g_t = 0u; g_relay_on = false; g_fires = 0; g_on_ms = 0u;
    g_qh = g_qn = 0; g_air_us = 0u;
    if (setjmp(g_done) == 0) { (void)fw_main(); }
    ok = (g_fires == want) &&
         ((want == 0) || ((g_fire[0] >= first_min) && (g_fire[0] <= first_max)));
    printf("%s %-58s pulses=%d at", ok ? "ok  " : "FAIL", name, g_fires);
    for (i = 0; (i < g_fires) && (i < 6); ++i) { printf(" %lu", (unsigned long)g_fire[i]); }
    printf(" ms\n");
    if (!ok) { g_failed = 1; }
}

#define T(name, cond) static bool name(uint32_t t) { return (cond); }
#define R(name, expr) static uint32_t name(uint32_t t) { return (expr); }
#define IN(a, b) ((t >= (a)) && (t < (b)))

T(m_short, IN(5000u, 5200u))
T(m_glitch, IN(5000u, 5020u))
T(m_hold60, IN(5000u, 65000u))
T(m_vdp5s, IN(5000u, 10000u))
T(m_boot, t < 8000u)
T(m_boot_again, (t < 8000u) || IN(9000u, 9200u))
T(m_two, IN(5000u, 5200u) || IN(9000u, 9200u))
T(m_mash, IN(5000u, 15000u) && ((t % 400u) < 200u))
T(m_cool_hold, IN(5000u, 5200u) || IN(6000u, 20000u))
T(m_bounce, IN(5000u, 5300u) && !(((t < 5025u) || (t > 5270u)) && ((t % 6u) < 2u)))
T(l_short, IN(2000u, 2300u))
T(l_cfg, IN(2000u, 7000u))
R(r_short, IN(5000u, 5400u) ? CODE_A : 0u)
R(r_hold60, IN(5000u, 65000u) ? CODE_A : 0u)
R(r_weak, (IN(5000u, 65000u) && ((t % 1500u) < 700u)) ? CODE_A : 0u)
R(r_unknown, IN(5000u, 8000u) ? CODE_B : 0u)
R(r_boot, (t < 20000u) ? CODE_A : 0u)
R(r_two, (IN(5000u, 5400u) || IN(9000u, 9400u)) ? CODE_A : 0u)
R(r_learn_hold, IN(4000u, 20000u) ? CODE_B : 0u)
R(r_learn_then, (IN(4000u, 8000u) || IN(10000u, 10400u)) ? CODE_B : 0u)
R(r_cfg_hold, IN(3000u, 40000u) ? CODE_A : 0u)

int main(void)
{
#define S(...) (&(scenario_t){__VA_ARGS__})
#if CONFIG_TRIGGER_ON_PRESS
    printf("-- fire on PRESS build\n");
    run("exit button, short press", S(m_short, never, silent, 12000u, 0u), 1, 5030u, 5040u);
    run("exit button, bouncing contact", S(m_bounce, never, silent, 12000u, 0u), 1, 5030u, 5080u);
    run("noise shorter than 30 ms", S(m_glitch, never, silent, 12000u, 0u), 0, 0u, 0u);
    run("CHILD HOLDS exit button 60 s", S(m_hold60, never, silent, 80000u, 0u), 1, 5030u, 5040u);
    run("door phone relay closed 5 s", S(m_vdp5s, never, silent, 20000u, 0u), 1, 5030u, 5040u);
    run("input already active at power-up", S(m_boot, never, silent, 15000u, 0u), 0, 0u, 0u);
    run("active at power-up, then new press", S(m_boot_again, never, silent, 15000u, 0u), 1, 9030u, 9040u);
    run("two presses 4 s apart", S(m_two, never, silent, 15000u, 0u), 2, 5030u, 5040u);
    run("CHILD TAPS exit button 10 s (2.5 s apart at best)", S(m_mash, never, silent, 25000u, 0u), 4, 5030u, 5300u);
    run("pressed in cool period and kept held", S(m_cool_hold, never, silent, 30000u, 0u), 1, 5030u, 5040u);
    run("held 60 s across 49-day timer wrap", S(m_hold60, never, silent, 80000u, 0xFFFFFFFFu - 6000u), 1, 5030u, 5040u);
    run("remote, short press", S(never, never, r_short, 12000u, 0u), 1, 5050u, 5250u);
    run("CHILD HOLDS remote 60 s", S(never, never, r_hold60, 80000u, 0u), 1, 5050u, 5250u);
    run("CHILD HOLDS remote 60 s, signal drops 0.8 s", S(never, never, r_weak, 80000u, 0u), 1, 5000u, 6400u);
    run("remote held at power-up", S(never, never, r_boot, 30000u, 0u), 0, 0u, 0u);
    run("remote, two presses", S(never, never, r_two, 15000u, 0u), 2, 5050u, 5250u);
    run("unknown remote", S(never, never, r_unknown, 12000u, 0u), 0, 0u, 0u);
    run("exit button works while remote is held", S(m_two, never, r_hold60, 80000u, 0u), 2, 5030u, 5040u);
    run("learn a remote and keep holding it", S(never, l_short, r_learn_hold, 30000u, 0u), 0, 0u, 0u);
    run("learn a remote, release, press it", S(never, l_short, r_learn_then, 20000u, 0u), 1, 10050u, 10250u);
    run("remote held through delay setup", S(never, l_cfg, r_cfg_hold, 50000u, 0u), 1, 3050u, 3250u);
#else
    printf("-- fire on RELEASE build (0.9.1 behaviour)\n");
    run("exit button, short press", S(m_short, never, silent, 12000u, 0u), 1, 5230u, 5240u);
    run("exit button held 60 s", S(m_hold60, never, silent, 80000u, 0u), 1, 65030u, 65040u);
    run("remote, short press", S(never, never, r_short, 12000u, 0u), 1, 5600u, 5750u);
    run("remote held 60 s", S(never, never, r_hold60, 80000u, 0u), 1, 65200u, 65350u);
    run("unknown remote", S(never, never, r_unknown, 12000u, 0u), 0, 0u, 0u);
    run("learn a remote and keep holding it", S(never, l_short, r_learn_hold, 30000u, 0u), 0, 0u, 0u);
#endif
    printf(g_failed ? "SIMULATION FAILED\n" : "PASS: simulation\n");
    return g_failed;
}
