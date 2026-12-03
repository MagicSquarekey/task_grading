param(
    [string]$Target = (Get-Location).Path,
    [ValidateSet('project', 'user')][string]$Scope = 'project',
    [string]$Editors = 'recommended',
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$Root = $PSScriptRoot
$Adapters = Join-Path $Root 'adapters'
$Skill = Join-Path $Root 'task-grading'
$Utf8 = New-Object System.Text.UTF8Encoding -ArgumentList $false

function Write-Step([string]$Message) {
    if ($DryRun) { Write-Host "[dry-run] $Message" } else { Write-Host "[install] $Message" }
}

function Install-File([string]$Source, [string]$Destination) {
    if (-not (Test-Path -LiteralPath $Source)) { throw "Missing adapter: $Source" }
    Write-Step "file  $Destination"
    if ($DryRun) { return }
    $dir = Split-Path -Parent $Destination
    if ($dir) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    Copy-Item -LiteralPath $Source -Destination $Destination -Force
}

function Install-Dir([string]$Source, [string]$Destination) {
    if (-not (Test-Path -LiteralPath (Join-Path $Source 'SKILL.md'))) { throw "Missing skill: $Source" }
    Write-Step "dir   $Destination"
    if ($DryRun) { return }
    New-Item -ItemType Directory -Force -Path $Destination | Out-Null
    Copy-Item -Path (Join-Path $Source '*') -Destination $Destination -Recurse -Force
}

function Install-Block([string]$Source, [string]$Destination) {
    if (-not (Test-Path -LiteralPath $Source)) { throw "Missing adapter: $Source" }
    Write-Step "block $Destination"
    if ($DryRun) { return }
    $block = (Get-Content -LiteralPath $Source -Raw -Encoding UTF8).TrimEnd()
    if (Test-Path -LiteralPath $Destination) {
        $existing = Get-Content -LiteralPath $Destination -Raw -Encoding UTF8
        $pattern = [regex]::Escape('<!-- task-grading:start -->') + '(?s).*?' + [regex]::Escape('<!-- task-grading:end -->')
        if ($existing -match $pattern) {
            $updated = [regex]::Replace($existing, $pattern, [System.Text.RegularExpressions.MatchEvaluator] { param($m) $block })
        } else {
            $updated = $existing.TrimEnd() + "`r`n`r`n" + $block
        }
    } else {
        $updated = $block
    }
    $dir = Split-Path -Parent $Destination
    if ($dir) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    [System.IO.File]::WriteAllText($Destination, $updated + "`r`n", $Utf8)
}

function Resolve-Editors([string]$Spec, [string[]]$All, [string[]]$Recommended) {
    switch ($Spec.ToLowerInvariant()) {
        'minimal' { return @('agents') }
        'recommended' { return $Recommended }
        'all' { return $All }
        default {
            return $Spec.Split(',') | ForEach-Object { $_.Trim().ToLowerInvariant() } | Where-Object { $_ }
        }
    }
}

$ProjectEditors = [ordered]@{
    agents   = @{ Kind = 'block'; Src = 'adapters/AGENTS.md'; Dst = 'AGENTS.md' }
    cursor   = @{ Kind = 'file'; Src = 'adapters/cursor/task-grading.mdc'; Dst = '.cursor/rules/task-grading.mdc' }
    copilot  = @{ Kind = 'file'; Src = 'adapters/copilot/task-grading.instructions.md'; Dst = '.github/instructions/task-grading.instructions.md' }
    claude   = @{ Kind = 'dir'; Src = 'task-grading'; Dst = '.claude/skills/task-grading' }
    cline    = @{ Kind = 'file'; Src = 'adapters/cline/task-grading.md'; Dst = '.clinerules/task-grading.md' }
    roo      = @{ Kind = 'file'; Src = 'adapters/roo/task-grading.md'; Dst = '.roo/rules/task-grading.md' }
    devin    = @{ Kind = 'file'; Src = 'adapters/devin/task-grading.md'; Dst = '.devin/rules/task-grading.md' }
    windsurf = @{ Kind = 'file'; Src = 'adapters/windsurf/task-grading.md'; Dst = '.windsurf/rules/task-grading.md' }
    continue = @{ Kind = 'file'; Src = 'adapters/continue/task-grading.md'; Dst = '.continue/rules/task-grading.md' }
    kiro     = @{ Kind = 'file'; Src = 'adapters/kiro/task-grading.md'; Dst = '.kiro/steering/task-grading.md' }
    trae     = @{ Kind = 'file'; Src = 'adapters/trae/task-grading.md'; Dst = '.trae/rules/task-grading.md' }
    zed      = @{ Kind = 'block'; Src = 'adapters/zed/task-grading.rules'; Dst = '.rules' }
    aider    = @{ Kind = 'block'; Src = 'adapters/aider/CONVENTIONS.md'; Dst = 'CONVENTIONS.md' }
    gemini   = @{ Kind = 'block'; Src = 'adapters/gemini/GEMINI.md'; Dst = 'GEMINI.md' }
}

$UserEditors = [ordered]@{
    zcode  = @{ Kind = 'dir'; Src = 'task-grading'; Dst = (Join-Path $env:USERPROFILE '.zcode\skills\task-grading') }
    claude = @{ Kind = 'dir'; Src = 'task-grading'; Dst = (Join-Path $env:USERPROFILE '.claude\skills\task-grading') }
    codex  = @{ Kind = 'dir'; Src = 'task-grading'; Dst = (Join-Path $env:USERPROFILE '.codex\skills\task-grading') }
    agents = @{ Kind = 'dir'; Src = 'task-grading'; Dst = (Join-Path $env:USERPROFILE '.agents\skills\task-grading') }
    devin  = @{ Kind = 'file'; Src = 'adapters/devin/task-grading.md'; Dst = (Join-Path $env:USERPROFILE '.devin\rules\task-grading.md') }
    kiro   = @{ Kind = 'file'; Src = 'adapters/kiro/task-grading.md'; Dst = (Join-Path $env:USERPROFILE '.kiro\steering\task-grading.md') }
    cline  = @{ Kind = 'file'; Src = 'adapters/cline/task-grading.md'; Dst = (Join-Path $env:USERPROFILE 'Documents\Cline\Rules\task-grading.md') }
}

$map = if ($Scope -eq 'project') { $ProjectEditors } else { $UserEditors }
$recommended = if ($Scope -eq 'project') { @('agents', 'cursor', 'copilot', 'claude') } else { @('zcode', 'claude', 'codex', 'agents') }
$selected = Resolve-Editors -Spec $Editors -All @($map.Keys) -Recommended $recommended

if ($Scope -eq 'project') {
    $Target = [System.IO.Path]::GetFullPath($Target)
    Write-Host "Target: $Target"
} else {
    Write-Host "Target: user profile ($env:USERPROFILE)"
}

foreach ($name in $selected) {
    if (-not $map.Contains($name)) {
        Write-Warning "Unknown editor '$name' for scope '$Scope' - skipped"
        continue
    }
    $entry = $map[$name]
    $src = if ($entry.Kind -eq 'dir') { $Skill } else { Join-Path $Root $entry.Src }
    $dst = if ($Scope -eq 'project') { Join-Path $Target $entry.Dst } else { $entry.Dst }
    switch ($entry.Kind) {
        'block' { Install-Block -Source $src -Destination $dst }
        'dir' { Install-Dir -Source $src -Destination $dst }
        default { Install-File -Source $src -Destination $dst }
    }
}

Write-Host 'Done. Restart the editor or start a new session to pick up the rule.'
