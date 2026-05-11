$ErrorActionPreference = "Continue"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$projectRoot = Resolve-Path (Join-Path $scriptDir "..\..\..\..")
$pythonExe = Join-Path $projectRoot "venv\Scripts\python.exe"
$posterScript = Join-Path $scriptDir "Facebook_Post_Bai_Fanpage.py"
$logDir = Join-Path $projectRoot "logs"
$logFile = Join-Path $logDir "fanpage_every_5_minutes.log"

if (!(Test-Path $logDir)) {
    New-Item -ItemType Directory -Path $logDir -Force | Out-Null
}

function Write-Log {
    param([string]$Message)
    $timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss K"
    Add-Content -Path $logFile -Encoding UTF8 -Value "[$timestamp] $Message"
}

Write-Log "Start fanpage auto post"

if (!(Test-Path $pythonExe)) {
    Write-Log "ERROR: Python venv not found at $pythonExe"
    exit 1
}

if (!(Test-Path $posterScript)) {
    Write-Log "ERROR: Poster script not found at $posterScript"
    exit 1
}

Push-Location $projectRoot
try {
    & $pythonExe $posterScript >> $logFile 2>&1
    $exitCode = $LASTEXITCODE
    Write-Log "Finished fanpage auto post with exit code $exitCode"
    exit $exitCode
}
catch {
    Write-Log "ERROR: $($_.Exception.Message)"
    exit 1
}
finally {
    Pop-Location
}
