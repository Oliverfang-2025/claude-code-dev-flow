# dev-flow installer (PowerShell) — Windows
# Usage:
#   irm https://gitee.com/oneHealer/claude-code-dev-flow/raw/main/scripts/install.ps1 | iex
# Or:
#   git clone <url> .claude/skills/dev-flow; .\.claude\skills\dev-flow\scripts\install.ps1

$ErrorActionPreference = "Stop"

$REPO = "https://gitee.com/oneHealer/claude-code-dev-flow.git"
$TARGET = ".claude/skills/dev-flow"
$CONFIG_DIR = ".dev-flow"
$CONFIG_FILE = "$CONFIG_DIR/config.md"
$Utf8NoBom = [System.Text.UTF8Encoding]::new($false)

function Read-Utf8File($Path) {
    return [System.IO.File]::ReadAllText((Resolve-Path $Path).Path, $Utf8NoBom)
}

function Append-Utf8File($Path, $Text) {
    [System.IO.File]::AppendAllText((Resolve-Path $Path).Path, $Text, $Utf8NoBom)
}

function Write-Utf8File($Path, $Text) {
    [System.IO.File]::WriteAllText($Path, $Text, $Utf8NoBom)
}

function Find-PosixShell {
    if (Get-Command sh -ErrorAction SilentlyContinue) { return "sh" }
    if (Get-Command bash -ErrorAction SilentlyContinue) { return "bash" }
    return $null
}

Write-Host "=== Claude Code Dev-Flow Installer ===" -ForegroundColor Blue
Write-Host ""

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Host "ERROR: git is required but was not found in PATH." -ForegroundColor Red
    exit 1
}

# 1. Verify project root
$markers = @(".git", "package.json", "pom.xml", "build.gradle", "go.mod", "Cargo.toml")
$hasMarker = $markers | Where-Object { Test-Path $_ }
if (-not $hasMarker) {
    Write-Host "⚠️  Warning: not in a project root" -ForegroundColor Yellow
    $confirm = Read-Host "Continue anyway? [y/N]"
    if ($confirm -ne "y") { exit 1 }
}

# 2. Install / update dev-flow
if (Test-Path $TARGET) {
    Write-Host "⚠️  $TARGET already exists." -ForegroundColor Yellow
    $confirm = Read-Host "Update via git pull? [Y/n]"
    if ($confirm -ne "n") {
        Push-Location $TARGET
        git pull origin main 2>$null
        if ($LASTEXITCODE -ne 0) {
            Write-Host "WARN: git pull failed (local clone / no origin). Keeping existing version." -ForegroundColor Yellow
        } else {
            Write-Host "✅ Updated dev-flow" -ForegroundColor Green
        }
        Pop-Location
    }
} else {
    Write-Host "→ Cloning dev-flow to $TARGET ..." -ForegroundColor Blue
    New-Item -ItemType Directory -Force -Path (Split-Path $TARGET) | Out-Null
    git clone --depth 1 $REPO $TARGET
    $VERSION = (Read-Utf8File "$TARGET/package.json" | ConvertFrom-Json).version
    if (-not $VERSION) { $VERSION = "unknown" }
    Write-Host "✅ Cloned dev-flow v$VERSION" -ForegroundColor Green
}

# 3. Create .dev-flow/config.md
if (Test-Path $CONFIG_FILE) {
    Write-Host "⚠️  $CONFIG_FILE already exists. Skipping." -ForegroundColor Yellow
} else {
    New-Item -ItemType Directory -Force -Path $CONFIG_DIR | Out-Null
    Copy-Item "$TARGET/.dev-flow.config.example.md" $CONFIG_FILE
    Write-Host "✅ Created $CONFIG_FILE from template" -ForegroundColor Green
    Write-Host "   👉 Edit $CONFIG_FILE to fill your project values" -ForegroundColor Yellow
}

# 4. .gitignore
if (Test-Path ".gitignore") {
    $gitignore = Read-Utf8File ".gitignore"
    if ($gitignore -notmatch "# dev-flow runtime state") {
        Append-Utf8File ".gitignore" "`n# dev-flow runtime state`n.dev-flow/learnings.md`n.dev-flow/metrics.md`n.dev-flow/flow-state/`n"
        Write-Host "✅ Added dev-flow runtime files to .gitignore" -ForegroundColor Green
    }
}

# 5. Deploy pre-commit hook
$HOOK_TARGET = ".githooks"
$HOOK_SHELL = Find-PosixShell
if (-not (Test-Path $HOOK_TARGET)) {
    New-Item -ItemType Directory -Force -Path $HOOK_TARGET | Out-Null
}
if (Test-Path "$HOOK_TARGET/pre-commit") {
    Write-Host "   $HOOK_TARGET/pre-commit already exists. Checking for dev-flow checks." -ForegroundColor Yellow
    $hookContent = Read-Utf8File "$HOOK_TARGET/pre-commit"
    if ($hookContent -notmatch "DEVFLOW_HOOK") {
        if ($HOOK_SHELL) {
            Write-Host "   Appending dev-flow commit gate to existing hook..." -ForegroundColor Blue
            $appendBlock = @'

# =============================================================================
# dev-flow status check (appended by dev-flow installer)
# =============================================================================
DEVFLOW_HOOK=".claude/skills/dev-flow/hooks/pre-commit"
if [ -f "$DEVFLOW_HOOK" ]; then
    if command -v sh >/dev/null 2>&1; then
        sh "$DEVFLOW_HOOK" || exit $?
    elif command -v bash >/dev/null 2>&1; then
        bash "$DEVFLOW_HOOK" || exit $?
    else
        echo "ERROR: dev-flow pre-commit gate requires Git Bash/sh on Windows."
        echo "       Install Git Bash or rerun scripts/install.ps1 after sh/bash is available."
        exit 1
    fi
else
    echo "ERROR: dev-flow pre-commit hook missing: $DEVFLOW_HOOK"
    exit 1
fi
'@
            Append-Utf8File "$HOOK_TARGET/pre-commit" $appendBlock
            Write-Host "   Appended dev-flow commit gate to existing hook" -ForegroundColor Green
        } else {
            Write-Host "WARN: existing pre-commit hook found, but sh/bash is not available." -ForegroundColor Yellow
            Write-Host "      dev-flow gate was NOT appended. Install Git Bash and rerun scripts/install.ps1." -ForegroundColor Yellow
        }
    }
} else {
    if ($HOOK_SHELL) {
        Copy-Item "$TARGET/hooks/pre-commit" "$HOOK_TARGET/pre-commit"
        Write-Host "   Deployed pre-commit hook to $HOOK_TARGET/ using $HOOK_SHELL" -ForegroundColor Green
    } else {
        $note = @'
dev-flow pre-commit gate was not installed.

Reason: scripts/install.ps1 could not find sh or bash in PATH.

On Windows this gate requires Git Bash/sh because hooks/pre-commit is a POSIX shell hook.
Install Git for Windows with Git Bash, then rerun:

  .\.claude\skills\dev-flow\scripts\install.ps1

No invalid bash hook was written.
'@
        Write-Utf8File "$HOOK_TARGET/dev-flow-pre-commit-requires-git-bash.txt" $note
        Write-Host "WARN: sh/bash not available; dev-flow pre-commit gate was not installed." -ForegroundColor Yellow
        Write-Host "      Install Git Bash and rerun scripts/install.ps1. No invalid bash hook was written." -ForegroundColor Yellow
    }
}
# Set hooksPath
if (Test-Path "$HOOK_TARGET/pre-commit") {
    $currentHooks = git config --get core.hooksPath 2>$null
    if ($currentHooks -ne $HOOK_TARGET) {
        git config core.hooksPath $HOOK_TARGET
        Write-Host "   Set git core.hooksPath to $HOOK_TARGET" -ForegroundColor Green
    }
} else {
    Write-Host "WARN: core.hooksPath unchanged because no executable pre-commit hook was deployed." -ForegroundColor Yellow
}

# 5b. (--with-gates) Deploy pre-push gate + register edit hooks
$WithGates = ($args -contains "--with-gates")
if ($WithGates) {
    if (Test-Path "$HOOK_TARGET/pre-push") {
        $pushContent = Read-Utf8File "$HOOK_TARGET/pre-push"
        if ($pushContent -notmatch "DEVFLOW_GATE_PREPUSH") {
            $pushBlock = @'

# DEVFLOW_GATE_PREPUSH (appended by dev-flow installer)
DEVFLOW_PREPUSH=".claude/skills/dev-flow/hooks/pre-push"
if [ -f "$DEVFLOW_PREPUSH" ]; then
    bash "$DEVFLOW_PREPUSH" || exit $?
fi
'@
            Append-Utf8File "$HOOK_TARGET/pre-push" $pushBlock
            Write-Host "   Appended dev-flow pre-push gate to existing hook" -ForegroundColor Green
        }
    } else {
        Copy-Item "$TARGET/hooks/pre-push" "$HOOK_TARGET/pre-push"
        Write-Host "   Deployed pre-push gate hook to $HOOK_TARGET/" -ForegroundColor Green
    }

    if (Get-Command node -ErrorAction SilentlyContinue) {
        $settingsAbs = Join-Path (Get-Location) ".claude\settings.json"
        $skillAbs = (Resolve-Path $TARGET).Path
        & node "$TARGET/scripts/gates/register-hooks.cjs" "$settingsAbs" "$skillAbs"
        if ($LASTEXITCODE -eq 0) {
            Write-Host "   Registered PreToolUse edit hooks in .claude/settings.json" -ForegroundColor Green
        } else {
            Write-Host "WARN: edit hooks registration failed (see message above)" -ForegroundColor Yellow
        }
    } else {
        Write-Host "WARN: node not found: edit hooks not registered (gates verify/push still usable)" -ForegroundColor Yellow
    }
}

# 6. Run doctor
Write-Host ""
Write-Host "→ Running doctor to validate config ..." -ForegroundColor Blue
if (Test-Path "$TARGET/scripts/doctor.ps1") {
    & "$TARGET/scripts/doctor.ps1"
} elseif (Get-Command bash -ErrorAction SilentlyContinue) {
    & bash "$TARGET/scripts/doctor.sh"
} else {
    Write-Host "WARN: doctor.ps1 not found and bash not available. Install Git Bash or run doctor later." -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=== Installation complete ===" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. Edit $CONFIG_FILE — fill in your project's build/paths/db/etc."
Write-Host "  2. In Claude Code: /dev-flow:quick | :standard | :full"
Write-Host "  3. See README.md for full docs"
