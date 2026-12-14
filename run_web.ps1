# User testing in the browser, on Windows (PowerShell). Same as `./run.sh <case> web <run-name> [agent]`.
#
#   powershell -ExecutionPolicy Bypass -File .\run_web.ps1 -Case 01-budget-holds -Run p01 -Agent proposed -Tester aahil
#
# Then open http://localhost:8080. When the participant presses "I'm done" on the page, the probes and
# survey continue in this window.
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("01-budget-holds", "02-must-have-features", "03-prices-match-source")]
    [string]$Case,
    [Parameter(Mandatory = $true)]
    [string]$Run,
    [ValidateSet("baseline", "proposed")]
    [string]$Agent = "baseline",
    [string]$Tester = "unknown",
    [switch]$Remote   # send model calls to Mixlayer (needs MIXLAYER_API_KEY in the environment) instead of Ollama
)
Set-Location $PSScriptRoot
$out = Join-Path (Get-Location).Path "cases\$Case\runs\$Agent-web\$Run"
if (Test-Path $out) { Write-Error "$out already exists; pick another run name."; exit 1 }
New-Item -ItemType Directory -Force -Path $out | Out-Null
$remoteArgs = @()
if ($Remote) {
    if (-not $env:MIXLAYER_API_KEY) { Write-Error "-Remote needs MIXLAYER_API_KEY in the environment."; exit 1 }
    $m = if ($env:MIXLAYER_MODEL) { $env:MIXLAYER_MODEL } else { "qwen/qwen3.5-4b-free" }
    $remoteArgs = @("-e", "LLM_BACKEND=mixlayer", "-e", "MIXLAYER_API_KEY", "-e", "MIXLAYER_MODEL=$m", "-e", "PI_MODEL=mixlayer/$m", "-e", "SIM_MODEL=$m", "-e", "CHECK_MODEL=$m")
}
& docker run --rm -it -p 8080:8080 --add-host=host.docker.internal:host-gateway @remoteArgs `
    -e "CASE=$Case" -e "MODE=web" -e "AGENT=$Agent" -e "TESTER=$Tester" `
    -v "${out}:/output" apt-search-tests
Write-Host "Outputs in $out"
