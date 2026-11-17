# One command for the test-case video on Windows (PowerShell). Start your screen recording first, then:
#
#   powershell -ExecutionPolicy Bypass -File .\record_video.ps1 -Case 01-budget-holds -Name aahil
#
# Same steps as record_video.sh: setup check, build, one baseline run with the simulated user,
# the breakdowns it found, the 5 committed baseline runs, then user testing where you play the user.
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("01-budget-holds", "02-must-have-features", "03-prices-match-source")]
    [string]$Case,
    [Parameter(Mandatory = $true)]
    [string]$Name
)
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
$repo = (Get-Location).Path
$run = "video-$Name-" + (Get-Date -Format "MMdd-HHmm")

function Banner($text) {
    Write-Host ""
    Write-Host ("=" * 72) -ForegroundColor Cyan
    Write-Host $text -ForegroundColor Cyan
    Write-Host ("=" * 72) -ForegroundColor Cyan
}

function Run-Agent($mode) {
    $out = Join-Path $repo "cases\$Case\runs\baseline-$mode\$run"
    New-Item -ItemType Directory -Force -Path $out | Out-Null
    $dockerArgs = @("run", "--rm")
    if ($mode -eq "human") { $dockerArgs += "-it" }
    $dockerArgs += @("--add-host=host.docker.internal:host-gateway",
        "-e", "CASE=$Case", "-e", "MODE=$mode", "-e", "AGENT=baseline", "-e", "TESTER=$Name",
        "-v", "${out}:/output", "apt-search-tests")
    & docker @dockerArgs
}

function Repo-Python($script, $arg1, $arg2) {
    # Runs the repo's helper scripts inside the image, so you don't need Python on Windows.
    & docker run --rm -v "${repo}:/repo" -w /repo apt-search-tests python3 $script $arg1 $arg2
}

Banner "STEP 0  Setup check"
docker info *> $null
if ($LASTEXITCODE -ne 0) { Write-Host "Docker is not running. Start Docker Desktop, wait until it says 'Engine running', and run this again." -ForegroundColor Red; exit 1 }
Write-Host "Docker: running"
try { $tags = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 5 }
catch { Write-Host "Ollama is not running. Open the Ollama app (llama icon in the system tray) and run this again." -ForegroundColor Red; exit 1 }
Write-Host "Ollama: running"
if (-not ($tags.models | Where-Object { $_.name -like "qwen3.5-studio*" })) {
    $memGB = [math]::Floor((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB)
    $size = if ($memGB -ge 16) { "4b" } else { "2b" }
    Write-Host "Model qwen3.5-studio not found. $memGB GB memory, so downloading Qwen3.5-$size (about 3-4 GB)..."
    ollama pull "qwen3.5:$size"
    if ($LASTEXITCODE -ne 0) { exit 1 }
    ollama create qwen3.5-studio -f "Modelfile-$size"
    if ($LASTEXITCODE -ne 0) { exit 1 }
}
Write-Host "Model: qwen3.5-studio ready"

Banner "STEP 1  Build the environment (one Docker image; every run starts a fresh container)"
docker build -t apt-search-tests .
if ($LASTEXITCODE -ne 0) { Write-Host "Build failed." -ForegroundColor Red; exit 1 }

Banner "STEP 2  Baseline agent, simulated user  (case $Case)"
Write-Host "An LLM plays the user from the persona in cases\$Case\case.json. The agent can only use"
Write-Host "the mock listing site and mock maps. This takes about 3-15 minutes."
Run-Agent "sim"

Banner "STEP 3  What went wrong in that run (graded against the frozen ground truth)"
Repo-Python "explain_run.py" "cases/$Case/runs/baseline-sim/$run"
Write-Host ""
Write-Host "Output files in cases\$Case\runs\baseline-sim\$run :"
Get-ChildItem "cases\$Case\runs\baseline-sim\$run" | ForEach-Object { Write-Host "  $($_.Name)" }

Banner "STEP 4  The 5 baseline runs in the repo: how many showed each breakdown"
Repo-Python "summarize.py" $Case "baseline-sim"

Banner "STEP 5  User testing: now YOU play the user"
Write-Host "Follow the task card. Press Enter to send the suggested first message, send one or two"
Write-Host "messages, type /done, then answer the probe questions and the survey."
Read-Host "Press Enter to start user testing"
Run-Agent "human"
Repo-Python "explain_run.py" "cases/$Case/runs/baseline-human/$run"

Banner "DONE  Stop your screen recording."
