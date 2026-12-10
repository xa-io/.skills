[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string]$ArtifactPath,
    [ValidatePattern('^[0-9a-fA-F]{64}$')]
    [string]$ExpectedSha256
)

$ErrorActionPreference = 'Stop'
$result = [ordered]@{
    status = 'missing'
    sha256 = $null
    size_bytes = $null
    assembly_identity = $null
    metadata_status = 'unavailable'
}

if ($ExpectedSha256) {
    $result.expected_sha256 = $ExpectedSha256.ToLowerInvariant()
}

if (Test-Path -LiteralPath $ArtifactPath -PathType Leaf) {
    $file = Get-Item -LiteralPath $ArtifactPath
    $result.size_bytes = $file.Length
    $result.sha256 = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    $result.status = 'observed'

    if ($ExpectedSha256) {
        $result.status = if ($result.sha256 -eq $result.expected_sha256) {
            'matches-expected'
        }
        else {
            'differs-from-expected'
        }
    }

    try {
        $assembly = [Reflection.AssemblyName]::GetAssemblyName($file.FullName)
        $publicKeyToken = $assembly.GetPublicKeyToken()
        $result.assembly_identity = [ordered]@{
            name = $assembly.Name
            version = $assembly.Version.ToString()
            culture = $assembly.CultureName
            public_key_token = if ($publicKeyToken) { [BitConverter]::ToString($publicKeyToken).Replace('-', '').ToLowerInvariant() } else { $null }
        }
        $result.metadata_status = 'read'
    }
    catch {
        $result.metadata_status = 'unreadable-or-unsupported'
    }
}

$result | ConvertTo-Json -Depth 4
