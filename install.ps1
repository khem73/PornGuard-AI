# Adds (or removes) the Guardian auto-start task for the current user.
# No administrator rights are needed. Run through install.bat or uninstall.bat.

param(
    [int]$Port = 8765,
    [switch]$Remove
)

$ErrorActionPreference = "Stop"
$TaskName = "Guardian detector"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
$Watchdog = Join-Path $Root "supervise.py"

if ($Remove) {
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" |
        Where-Object { $_.CommandLine -and $_.CommandLine.Contains($Root) } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Write-Host "Guardian auto-start removed. The detector is stopped."
    exit 0
}

if (-not (Test-Path $Watchdog)) { throw "supervise.py was not found next to install.ps1." }

$cmd = Get-Command pythonw.exe -ErrorAction SilentlyContinue
if (-not $cmd) { $cmd = Get-Command python.exe -ErrorAction SilentlyContinue }
if (-not $cmd) { throw "Python was not found. Install Python 3.10 or newer and tick 'Add python.exe to PATH'." }
$Exe = $cmd.Source
if ($Exe -match 'python\.exe$') {
    $quiet = $Exe -replace 'python\.exe$', 'pythonw.exe'
    if (Test-Path $quiet) { $Exe = $quiet }
}

$action = New-ScheduledTaskAction -Execute $Exe -Argument "`"$Watchdog`" --port $Port" -WorkingDirectory $Root
$trigger = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
    -ExecutionTimeLimit ([TimeSpan]::Zero) -StartWhenAvailable `
    -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
$principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

Register-ScheduledTask -TaskName $TaskName -Action $action -Trigger $trigger `
    -Settings $settings -Principal $principal -Force | Out-Null
Start-ScheduledTask -TaskName $TaskName

Write-Host "Guardian detector now starts at every logon."
Write-Host "Waiting for the model ..."
for ($i = 0; $i -lt 60; $i++) {
    Start-Sleep -Seconds 2
    try {
        $resp = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/health" -TimeoutSec 2
        if ($resp.ok) {
            Write-Host "Detector is ready: http://127.0.0.1:$Port/health"
            Write-Host "Test page:        http://127.0.0.1:$Port/demo/"
            Write-Host "Log file:         $Root\logs\guardian.log"
            exit 0
        }
    } catch { }
}
Write-Warning "The task is installed, but the detector did not answer in 2 minutes. Read $Root\logs\guardian.log."
