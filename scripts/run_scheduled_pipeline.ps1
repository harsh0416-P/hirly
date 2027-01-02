$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$python = Join-Path $root ".venv\Scripts\python.exe"
$logDir = Join-Path $root "logs"

New-Item -ItemType Directory -Path $logDir -Force | Out-Null

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss_fff"
$logFile = Join-Path $logDir "pipeline_$timestamp.log"

"Started: $(Get-Date -Format o)" | Out-File $logFile

& $python -u -m src.pipeline.run_pipeline >> $logFile 2>&1

$exitCode = $LASTEXITCODE

"Finished: $(Get-Date -Format o)" | Add-Content $logFile
"Exit code: $exitCode" | Add-Content $logFile

Get-ChildItem $logDir -Filter "pipeline_*.log" -File |
    Where-Object {
        $_.LastWriteTime -lt (Get-Date).AddDays(-30)
    } |
    Remove-Item -Force

Get-Content $logFile -Tail 15

exit $exitCode
