$ErrorActionPreference = "Stop"

$package = Get-AppxPackage -Name "PornGuardAI.Development"
if ($package) {
    Remove-AppxPackage -Package $package.PackageFullName
    Write-Host "PornGuard AI development preview removed from this Windows user."
} else {
    Write-Host "PornGuard AI development preview is not installed for this user."
}

$certificatePath = Join-Path $PSScriptRoot "PornGuardAI-Development.cer"
if (Test-Path $certificatePath) {
    $certificate = [System.Security.Cryptography.X509Certificates.X509Certificate2]::new($certificatePath)
    $thumbprint = $certificate.Thumbprint
    $command = 'Get-ChildItem "Cert:\LocalMachine\TrustedPeople" | Where-Object { $_.Thumbprint -eq "' + $thumbprint + '" } | Remove-Item -ErrorAction Stop'
    Write-Host "Windows will ask for administrator approval to remove the preview certificate trust."
    $process = Start-Process -FilePath "powershell.exe" -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", $command) -Verb RunAs -Wait -PassThru
    if ($process.ExitCode -ne 0) {
        Write-Warning "The app was removed, but the development certificate trust was not removed."
    } else {
        Write-Host "Development certificate trust removed."
    }
}
