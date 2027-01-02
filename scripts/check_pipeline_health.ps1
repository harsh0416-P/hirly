$task = Get-ScheduledTask -TaskName "HirlyJobRefresh"
$info = Get-ScheduledTaskInfo -TaskName "HirlyJobRefresh"

$logDir = Join-Path (Split-Path -Parent $PSScriptRoot) "logs"

$latest = Get-ChildItem $logDir -Filter "pipeline_*.log" -File |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

Write-Host "========================================"
Write-Host "HIRLY - PIPELINE HEALTH MONITOR"
Write-Host "========================================"

Write-Host "Scheduler state: $($task.State)"
Write-Host "Last execution: $($info.LastRunTime)"
Write-Host "Next execution: $($info.NextRunTime)"
Write-Host "Last exit code: $($info.LastTaskResult)"
Write-Host "Missed runs: $($info.NumberOfMissedRuns)"

if ($latest) {
    Write-Host "Latest log: $($latest.Name)"

    $content = Get-Content $latest.FullName -Raw

    $age = ((Get-Date) - $latest.LastWriteTime).TotalHours

    if ($task.State -eq "Running") {
        Write-Host "Health: RUNNING" -ForegroundColor Cyan
    }
    elseif (
        $task.State -eq "Ready" -and
        $info.LastTaskResult -eq 0 -and
        $content -match "Exit code: 0\s*$" -and
        $age -le 7
    ) {
        Write-Host "Health: HEALTHY" -ForegroundColor Green
    }
    else {
        Write-Host "Health: NEEDS ATTENTION" -ForegroundColor Red
    }
}
else {
    Write-Host "Health: NO LOGS FOUND" -ForegroundColor Yellow
}

Write-Host "========================================"
