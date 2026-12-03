# Sync the task-grading skill to every editor's user-level skills root.
# Source of truth: .\task-grading. Run after editing SKILL.md or references\.
$ErrorActionPreference = 'Stop'

$source = Join-Path $PSScriptRoot 'task-grading'
$targets = @(
    (Join-Path $env:USERPROFILE '.zcode\skills\task-grading'),
    (Join-Path $env:USERPROFILE '.claude\skills\task-grading'),
    (Join-Path $env:USERPROFILE '.codex\skills\task-grading'),
    (Join-Path $env:USERPROFILE '.agents\skills\task-grading')
)

if (-not (Test-Path (Join-Path $source 'SKILL.md'))) {
    throw "Source skill not found: $source"
}

foreach ($target in $targets) {
    $item = Get-Item -LiteralPath $target -Force -ErrorAction SilentlyContinue
    if ($item -and $item.LinkType) {
        Write-Host "[skip] link already points to source: $target"
        continue
    }
    New-Item -ItemType Directory -Force -Path $target | Out-Null
    Copy-Item -Path (Join-Path $source '*') -Destination $target -Recurse -Force
    Write-Host "[sync] $target"
}

$sourceHash = (Get-FileHash -Algorithm SHA256 (Join-Path $source 'SKILL.md')).Hash
foreach ($target in $targets) {
    $file = Join-Path $target 'SKILL.md'
    if (-not (Test-Path $file)) { Write-Host "[fail] missing: $file"; continue }
    $hash = (Get-FileHash -Algorithm SHA256 $file).Hash
    if ($hash -eq $sourceHash) { Write-Host "[ok]   $target" }
    else { Write-Host "[DIFF] $target" }
}
