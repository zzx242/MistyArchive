# One-click check: build HAP + run unit tests + regenerate the report.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File docs\tools\check_all.ps1
# ASCII-only on purpose: works in Windows PowerShell 5.1 and PowerShell 7.

$ErrorActionPreference = 'Continue'
$root = Resolve-Path (Join-Path $PSScriptRoot '..\..')
Set-Location $root

if (-not $env:DEVECO_SDK_HOME) { $env:DEVECO_SDK_HOME = 'D:\HarmonyOS\DevEcoStudio\sdk' }
$studio = Split-Path $env:DEVECO_SDK_HOME -Parent
$hvigorw = Join-Path $studio 'tools\hvigor\bin\hvigorw.bat'
$env:Path = "$(Join-Path $studio 'tools\node');$(Join-Path $studio 'tools\ohpm\bin');$(Split-Path $hvigorw -Parent);$env:Path"

# Prefer the Python runtime that has python-docx installed.
$python = 'C:\Users\zzx\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
if (-not (Test-Path $python)) {
    $python = (Get-Command python -ErrorAction SilentlyContinue).Source
    if (-not $python) { throw 'Python not found' }
}
$env:PYTHONIOENCODING = 'utf-8'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

Write-Host '== 1/3 build HAP ==' -ForegroundColor Cyan
$build = cmd /c "`"$hvigorw`" assembleHap --no-daemon 2>&1"
if ($LASTEXITCODE -ne 0) {
    $build | Select-Object -Last 25
    throw 'BUILD FAILED'
}
$hap = Get-ChildItem 'entry\build\default\outputs\default' -Filter '*.hap' | Select-Object -First 1
$logDir = Join-Path $root 'docs\logs'
New-Item -ItemType Directory -Path $logDir -Force | Out-Null
$build | Out-File -FilePath (Join-Path $logDir 'build.log') -Encoding utf8
Write-Host ("   BUILD SUCCESSFUL - {0} ({1:N2} MB)" -f $hap.Name, ($hap.Length / 1MB)) -ForegroundColor Green

Write-Host '== 2/3 unit tests ==' -ForegroundColor Cyan
$test = cmd /c "`"$hvigorw`" --mode module -p module=entry@default -p product=default test --no-daemon 2>&1"
$test | Out-File -FilePath (Join-Path $logDir 'test.log') -Encoding utf8
$result = 'entry\.test\default\intermediates\test\coverage_data\test_result.txt'
if (-not (Test-Path $result)) { throw 'test_result.txt not found - tests did not run' }
$summary = (Get-Content $result -Encoding UTF8 | Select-Object -Last 1).Trim()
Write-Host "   $summary" -ForegroundColor Green
if ($summary -notmatch 'Failure: 0' -or $summary -notmatch 'Error: 0') { throw "tests failed: $summary" }

Write-Host '== 3/5 regenerate report ==' -ForegroundColor Cyan
& $python 'docs\tools\build_report.py'
if ($LASTEXITCODE -ne 0) { throw 'report generation failed' }
& $python 'docs\tools\verify_hap.py'
if ($LASTEXITCODE -ne 0) { throw 'hap verification failed' }

Write-Host '== 4/5 number consistency ==' -ForegroundColor Cyan
& $python 'docs\tools\check_numbers.py'
if ($LASTEXITCODE -ne 0) { throw 'number consistency check failed' }

Write-Host '== 5/5 report self-check ==' -ForegroundColor Cyan
& $python 'docs\tools\check_docx.py'
if ($LASTEXITCODE -ne 0) { throw 'report self-check failed' }

Write-Host ''
Write-Host 'ALL GREEN: build ok, tests ok, report regenerated and verified.' -ForegroundColor Green
