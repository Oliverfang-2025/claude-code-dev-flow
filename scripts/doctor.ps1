$ErrorActionPreference = "Stop"

$Config = ".dev-flow/config.md"
$ScriptDir = if ($PSCommandPath) { Split-Path -Parent $PSCommandPath } else { (Get-Location).Path }
$PluginRoot = $null
try {
    $PluginRoot = (Resolve-Path (Join-Path $ScriptDir "..")).Path
} catch {
    $PluginRoot = $null
}
$Pass = 0
$Fail = 0
$Warn = 0

function Ok($Message) {
    Write-Host "OK   $Message" -ForegroundColor Green
    $script:Pass++
}

function Fail($Message) {
    Write-Host "FAIL $Message" -ForegroundColor Red
    $script:Fail++
}

function Warn($Message) {
    Write-Host "WARN $Message" -ForegroundColor Yellow
    $script:Warn++
}

function Get-FirstExistingPath($Candidates) {
    foreach ($path in $Candidates) {
        if ($path -and (Test-Path $path)) {
            return $path
        }
    }
    return $null
}

Write-Host "=== dev-flow doctor (PowerShell) ==="
Write-Host ""

if (-not (Test-Path $Config)) {
    Fail "$Config not found. Run install.ps1 first."
    Write-Host ""
    Write-Host "Summary: $Pass passed, $Fail failed, $Warn warnings"
    exit 1
}
Ok "$Config exists"

$Raw = Get-Content -Path $Config -Raw -Encoding UTF8
if (-not $Raw.StartsWith("---")) {
    Fail "$Config missing YAML frontmatter (must start with ---)"
}

$Match = [regex]::Match($Raw, "(?s)^---\r?\n(.*?)\r?\n---")
if (-not $Match.Success) {
    Fail "$Config missing closing YAML frontmatter marker"
    Write-Host ""
    Write-Host "Summary: $Pass passed, $Fail failed, $Warn warnings"
    exit 1
}

$Frontmatter = $Match.Groups[1].Value

function Has-KeyValue($Section, $Key) {
    $Pattern = "(?ms)^$([regex]::Escape($Section)):\s*$.*?^\s+$([regex]::Escape($Key)):\s*\S+"
    return [regex]::IsMatch($Frontmatter, $Pattern)
}

function Required($Section, $Key) {
    if (Has-KeyValue $Section $Key) {
        Ok "$Section.$Key configured"
    } else {
        Fail "$Section.$Key missing or empty"
    }
}

function Optional($Section, $Key) {
    if (Has-KeyValue $Section $Key) {
        Ok "$Section.$Key configured"
    } else {
        Warn "$Section.$Key empty (some features may degrade)"
    }
}

Required "project" "name"
Required "project" "default_branch"
Required "stack" "language"
Required "build" "backend_full"
Required "paths" "plan_dir"

Optional "stack" "frontend"
Optional "stack" "database"
Optional "build" "frontend_install"
Optional "paths" "worktree_root"

if ($Frontmatter -match "(?m)^test_accounts:") {
    Ok "test_accounts configured"
} else {
    Warn "test_accounts empty (E2E multi-role validation degraded)"
}

if ($Frontmatter -match "(?m)^patterns_enabled:") {
    Ok "patterns_enabled configured"
} else {
    Warn "patterns_enabled empty (no stack-specific patterns activated)"
}

if ($Frontmatter -match "my-project|example-project|your-project|src/main/java/com/example|项目一句话描述") {
    Warn "config still contains template/generic example values; edit .dev-flow/config.md for your project"
}

if ($Frontmatter -match "(?m)^project_rules:") {
    Ok "project_rules section present"
    # 验证 project_rules 引用的文件是否存在
    $RulePaths = [regex]::Matches($Frontmatter, '\.claude/rules/[A-Za-z0-9_./-]+\.md') | ForEach-Object { $_.Value } | Sort-Object -Unique
    foreach ($path in $RulePaths) {
        if (Test-Path $path) {
            Ok "  found: $path"
        } else {
            Warn "  missing: $path (rule not in this project)"
        }
    }
} else {
    Warn "project_rules section absent (M/L phase Required Reading skipped)"
}

# 检查未解析的 {{config.*}} 占位符
$SkillDirCandidates = @(
    ".claude/skills/dev-flow",
    ".codex/skills/dev-flow",
    "skills/dev-flow"
)
if ($PluginRoot) {
    $SkillDirCandidates += (Join-Path $PluginRoot "skills/dev-flow")
}
$SkillDir = Get-FirstExistingPath $SkillDirCandidates

if ($SkillDir) {
    $Unresolved = Get-ChildItem -Path $SkillDir -Recurse -Filter "*.md" -File |
        Where-Object { $_.FullName -notmatch 'node_modules|\.dev-flow\.config\.example\.md|REFACTOR_NOTES\.md|_common\.md' } |
        Select-String -Pattern '{{config\.' -SimpleMatch |
        Select-Object -ExpandProperty Path -Unique
    if ($Unresolved.Count -gt 0) {
        Ok "Placeholders detected in $($Unresolved.Count) files (will be replaced at runtime)"
    }
}

# Python check (required by pre-commit hook encoding checks)
if (Get-Command python3 -ErrorAction SilentlyContinue) {
    Ok "python3 found (pre-commit encoding checks available)"
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    Ok "python found (pre-commit encoding checks available)"
} else {
    Warn "python not found (pre-commit encoding checks will be skipped)"
}

$SkillFileCandidates = @(
    ".claude/skills/dev-flow/SKILL.md",
    ".codex/skills/dev-flow/SKILL.md",
    "skills/dev-flow/SKILL.md"
)
if ($PluginRoot) {
    $SkillFileCandidates += (Join-Path $PluginRoot "skills/dev-flow/SKILL.md")
}

if (Get-FirstExistingPath $SkillFileCandidates) {
    Ok "SKILL.md present"
} else {
    Fail "SKILL.md missing - dev-flow not properly installed"
}

Write-Host ""
Write-Host "=== Summary ==="
Write-Host "Passed:   $Pass" -ForegroundColor Green
if ($Warn -gt 0) { Write-Host "Warnings: $Warn" -ForegroundColor Yellow }
if ($Fail -gt 0) { Write-Host "Failed:   $Fail" -ForegroundColor Red }

if ($Fail -gt 0) {
    Write-Host ""
    Write-Host "Doctor failed. Fix errors above." -ForegroundColor Red
    exit 1
}

if ($Warn -gt 0) {
    Write-Host ""
    Write-Host "Doctor passed with warnings." -ForegroundColor Yellow
    exit 0
}

Write-Host ""
Write-Host "All checks passed!" -ForegroundColor Green
exit 0
