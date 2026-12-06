$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
Write-Host 'RELAY v3.4 - Windows setup and CPU checks'
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    $created = $false
    if (Get-Command py -ErrorAction SilentlyContinue) {
        foreach ($version in @('-3.13','-3.12','-3.11')) {
            $ErrorActionPreference = 'Continue'
            & py $version -c 'import sys' 2>$null
            $found = ($LASTEXITCODE -eq 0)
            $ErrorActionPreference = 'Stop'
            if ($found) {
                & py $version -m venv (Join-Path $projectRoot '.venv')
                if ($LASTEXITCODE -ne 0) { throw 'Could not create the project virtual environment.' }
                $created = $true
                break
            }
        }
    }
    if (-not $created -and (Get-Command python -ErrorAction SilentlyContinue)) {
        & python -c 'import sys; sys.exit(0 if (3,11) <= sys.version_info[:2] < (3,14) else 1)'
        if ($LASTEXITCODE -eq 0) {
            & python -m venv (Join-Path $projectRoot '.venv')
            if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed.' }
            $created = $true
        }
    }
    if (-not $created) { throw 'Install Python 3.13 (64-bit) with the Python launcher from python.org. This package supports Python 3.11-3.13.' }
}
& $python -m relay verify
if ($LASTEXITCODE -ne 0) { throw 'Package integrity failed. Use INSTALL_V3_4.cmd for the supplied upgrade, or extract the complete matching release into a new folder. Do not refresh hashes to bypass the failure.' }
& $python scripts\check_dependencies.py
if ($LASTEXITCODE -ne 0) {
    & $python -m pip install -r requirements.txt --index-url https://pypi.org/simple --retries 8 --timeout 60 --disable-pip-version-check
    if ($LASTEXITCODE -ne 0) { throw 'Dependency download failed. Existing files are safe. Restore internet access and rerun this launcher; installed packages are reused.' }
}
& $python -m relay prepare
if ($LASTEXITCODE -ne 0) { throw 'Data or trained-artifact check failed.' }
& $python -m relay check
if ($LASTEXITCODE -ne 0) { throw 'Verification tests failed; see the first failure above.' }
Write-Host 'Setup and CPU checks passed. No prior project version is required.' -ForegroundColor Green
