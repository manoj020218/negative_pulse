[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
$repoRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$gcc = (Get-Command gcc -ErrorAction SilentlyContinue).Source
if (-not $gcc) {
    throw 'Host GCC is required for unit tests.'
}

$outputDir = Join-Path $repoRoot 'build\host-tests'
$testExe = Join-Path $outputDir 'firmware_tests.exe'
New-Item -ItemType Directory -Force -Path $outputDir | Out-Null

$arguments = @(
    '-std=c11', '-Wall', '-Wextra', '-Werror', '-Wshadow', '-Wconversion',
    '-Ifirmware/include', '-Ifirmware/src', '-Ifirmware/tests',
    'firmware/src/buttons.c',
    'firmware/src/relay.c',
    'firmware/src/remote.c',
    'firmware/src/rf_decoder.c',
    'firmware/src/storage_logic.c',
    'firmware/tests/test_main.c',
    'firmware/tests/test_rf_decoder.c',
    'firmware/tests/test_button_state.c',
    'firmware/tests/test_storage_logic.c',
    'firmware/tests/test_relay_remote.c',
    '-o', $testExe
)

Push-Location $repoRoot
try {
    & $gcc @arguments
    if ($LASTEXITCODE -ne 0) { throw 'Host test compilation failed.' }
    & $testExe
    if ($LASTEXITCODE -ne 0) { throw 'Host unit tests failed.' }

    # The real main.c against simulated pins, remote and time, in both builds.
    foreach ($onPress in 1, 0) {
        $simExe = Join-Path $outputDir "sim_onpress$onPress.exe"
        $common = @('-std=gnu11', '-Wall', '-Wextra', '-Werror', '-Wshadow',
            "-DCONFIG_TRIGGER_ON_PRESS=$onPress", '-Ifirmware/tests/sim_ch32fun',
            '-Ifirmware/include', '-Ifirmware/src')
        $mainObj = Join-Path $outputDir "main_onpress$onPress.o"
        & $gcc @common '-Dmain=fw_main' '-c' 'firmware/src/main.c' '-o' $mainObj
        if ($LASTEXITCODE -ne 0) { throw 'Simulation compilation failed.' }
        & $gcc @common '-Wno-unused-function' '-Wno-unused-const-variable' 'firmware/tests/sim_app.c' $mainObj `
            'firmware/src/buttons.c' 'firmware/src/relay.c' 'firmware/src/remote.c' `
            'firmware/src/rf_decoder.c' 'firmware/src/storage_logic.c' '-o' $simExe
        if ($LASTEXITCODE -ne 0) { throw 'Simulation compilation failed.' }
        & $simExe
        if ($LASTEXITCODE -ne 0) { throw 'Simulation failed.' }
    }
}
finally {
    Pop-Location
}
