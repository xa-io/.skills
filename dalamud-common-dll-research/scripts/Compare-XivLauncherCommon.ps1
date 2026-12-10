[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string]$ReferencePath,
    [Parameter(Mandatory)]
    [string]$CandidatePath
)

$ErrorActionPreference = 'Stop'
$statusScript = Join-Path $PSScriptRoot 'Get-XivLauncherCommonStatus.ps1'
$reference = & $statusScript -ArtifactPath $ReferencePath | ConvertFrom-Json
$candidate = & $statusScript -ArtifactPath $CandidatePath | ConvertFrom-Json
$comparison = 'incomplete'
if ($reference.sha256 -and $candidate.sha256) {
    $comparison = if ($reference.sha256 -eq $candidate.sha256) { 'same-bytes' } else { 'different-bytes' }
}

[ordered]@{
    comparison_status = $comparison
    reference = $reference
    candidate = $candidate
} | ConvertTo-Json -Depth 6
