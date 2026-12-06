$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw 'Run 01_SETUP_WINDOWS.cmd once in this extracted folder first.' }
$ErrorActionPreference = 'Continue'
& $python -m relay start
$startupExit = $LASTEXITCODE
$ErrorActionPreference = 'Stop'
if ($startupExit -ne 0) { Write-Warning 'Ollama is not ready for live agent runs. The dashboard will still open for saved replay and CPU telemetry. Read the startup error above before trying live agents.' }
& $python -m relay serve
if ($LASTEXITCODE -ne 0) { throw 'Dashboard stopped with an error.' }
