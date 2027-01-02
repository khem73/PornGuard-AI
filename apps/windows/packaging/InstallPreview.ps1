$ErrorActionPreference = "Stop"

$package = Get-ChildItem -Path $PSScriptRoot -Filter "PornGuardAI.App_*_x64.msix" -File | Select-Object -First 1
$certificatePath = Join-Path $PSScriptRoot "PornGuardAI-Development.cer"
$runtime = Join-Path $PSScriptRoot "Dependencies/x64/Microsoft.WindowsAppRuntime.2.msix"

if (-not $package) { throw "Application MSIX not found in this folder." }
if (-not (Test-Path $certificatePath)) { throw "Development certificate file is missing." }
if (-not (Test-Path $runtime)) { throw "Windows App Runtime x64 dependency package is missing." }

$certificate = [System.Security.Cryptography.X509Certificates.X509Certificate2]::new($certificatePath)
if ($certificate.Subject -ne "CN=PornGuard AI Development") {
    throw "Unexpected certificate subject. Do not install this package."
}

$trusted = Get-ChildItem "Cert:\LocalMachine\TrustedPeople" | Where-Object { $_.Thumbprint -eq $certificate.Thumbprint } | Select-Object -First 1
if (-not $trusted) {
    Write-Host "Windows will ask for administrator approval to trust this test-only certificate."
    $escapedPath = $certificatePath.Replace("'", "''")
    $command = "Import-Certificate -FilePath '$escapedPath' -CertStoreLocation 'Cert:\LocalMachine\TrustedPeople' -ErrorAction Stop | Out-Null"
    $process = Start-Process -FilePath "powershell.exe" -ArgumentList @("-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", $command) -Verb RunAs -Wait -PassThru
    if ($process.ExitCode -ne 0) { throw "The development certificate was not trusted. Installation cancelled." }
}

$signature = Get-AuthenticodeSignature -FilePath $package.FullName
if (-not $signature.SignerCertificate -or $signature.SignerCertificate.Thumbprint -ne $certificate.Thumbprint) {
    throw "The package was not signed by the supplied development certificate."
}
if ($signature.Status -eq "HashMismatch" -or $signature.Status -eq "NotSigned") {
    throw "The package signature is missing or the package contents do not match the signature: $($signature.Status)"
}
if ($signature.Status -ne "Valid" -and $signature.Status -ne "UnknownError") {
    throw "Unexpected package-signature status: $($signature.Status) $($signature.StatusMessage)"
}
if ($signature.Status -eq "UnknownError" -and $signature.StatusMessage -notmatch "root certificate") {
    throw "Unexpected package-signature error: $($signature.StatusMessage)"
}

Write-Host "The signing certificate matches the package. Windows package deployment will now enforce package integrity and Trusted People policy."
Add-AppxPackage -Path $package.FullName -DependencyPath $runtime
$installed = Get-AppxPackage -Name "PornGuardAI.Development"
if (-not $installed) { throw "Windows did not register PornGuard AI after package installation." }
Write-Host "Installation verified for the current Windows user. Find PornGuard AI in the Start menu."
Write-Host "This preview stores rules locally and can hand them to the browser extension; it is not Windows-wide filtering."
