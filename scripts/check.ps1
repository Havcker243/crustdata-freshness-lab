# Freshness Lab local check script.
# Runs the test suite and a quick end-to-end simulation.
# Uses `python -m ...` throughout so no pip-installed .exe wrapper is launched
# (those wrappers can briefly flash a cmd window on some Windows setups).

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

$venvPython = Join-Path $repoRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    Write-Host "[check] Creating .venv ..." -ForegroundColor Cyan
    python -m venv .venv
}

Write-Host "[check] Ensuring deps are installed ..." -ForegroundColor Cyan
& $venvPython -m pip install --quiet --upgrade pip
& $venvPython -m pip install --quiet -e ".[dev]"

Write-Host "[check] Running pytest ..." -ForegroundColor Cyan
& $venvPython -m pytest -q
if ($LASTEXITCODE -ne 0) {
    Write-Host "[check] pytest failed" -ForegroundColor Red
    exit $LASTEXITCODE
}

Write-Host ""
Write-Host "[check] Running a 2-day simulation (JSON output) ..." -ForegroundColor Cyan
& $venvPython -m freshness_lab.cli run --duration-days 2 --rps 1 --companies 50 --people 50 --ttl-hours 12 --json

Write-Host ""
Write-Host "[check] Done." -ForegroundColor Green
