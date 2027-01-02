$mutex = New-Object System.Threading.Mutex(
    $false, "Local\HirlyJobPipeline"
)

$acquired = $false
$exitCode = 1

try {
    try {
        $acquired = $mutex.WaitOne(0)
    }
    catch [System.Threading.AbandonedMutexException] {
        $acquired = $true
    }

    if (-not $acquired) {
        Write-Output "[SKIPPED] Hirly pipeline is already running."
        $exitCode = 2
    }
    else {
        $runner = Join-Path $PSScriptRoot "run_scheduled_pipeline.ps1"

        & powershell.exe -NoProfile -File $runner

        $exitCode = $LASTEXITCODE
    }
}
finally {
    if ($acquired) {
        $mutex.ReleaseMutex()
    }

    $mutex.Dispose()
}

exit $exitCode
