#include "relay.h"

static bool deadline_reached(uint32_t now, uint32_t deadline)
{
    return (int32_t)(now - deadline) >= 0;
}

void relay_init(relay_state_t *state, uint32_t pulse_ms)
{
    state->active = false;
    state->pulse_ms = pulse_ms;
    state->deadline_ms = 0u;
    state->cooldown_ms = 0u;
    state->cooling = false;
}

bool relay_trigger(relay_state_t *state, uint32_t now_ms)
{
    bool changed = !state->active;

    if (state->cooling && deadline_reached(now_ms, state->deadline_ms)) {
        state->cooling = false;
    }
    if (state->cooling || (state->active && (state->cooldown_ms != 0u))) {
        return false;
    }
    state->active = true;
    state->deadline_ms = now_ms + state->pulse_ms;
    return changed;
}

bool relay_update(relay_state_t *state, uint32_t now_ms)
{
    if (state->active && deadline_reached(now_ms, state->deadline_ms)) {
        state->active = false;
        if (state->cooldown_ms != 0u) {
            state->cooling = true;
            state->deadline_ms = now_ms + state->cooldown_ms;
        }
        return true;
    }
    if (state->cooling && deadline_reached(now_ms, state->deadline_ms)) {
        state->cooling = false;
    }
    return false;
}
