# bump-version.ps1 — Multi-file version sync for dev-flow (Windows PowerShell)
# Usage: powershell -ExecutionPolicy Bypass -File scripts/bump-version.ps1 [major|minor|patch] [-DryRun]
$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptDir
$ConfigPath = Join-Path $RootDir ".version-bump.json"

# 解析参数
$BumpType = "patch"
$DryRun = $false

foreach ($arg in $args) {
    switch ($arg) {
        { $_ -in "major", "minor", "patch" } { $BumpType = $_ }
        "-DryRun" { $DryRun = $true }
        default { Write-Host "Unknown argument: $arg" -ForegroundColor Yellow }
    }
}

if (-not (Test-Path $ConfigPath)) {
    Write-Host "ERROR: .version-bump.json not found at $ConfigPath" -ForegroundColor Red
    exit 1
}

# 读取配置
$Config = Get-Content $ConfigPath -Raw | ConvertFrom-Json
$Current = $Config.currentVersion

if (-not $Current) {
    Write-Host "ERROR: Could not parse currentVersion from .version-bump.json" -ForegroundColor Red
    exit 1
}

# 计算新版本号
$parts = $Current.Split(".")
$Major = [int]$parts[0]
$Minor = [int]$parts[1]
$Patch = [int]$parts[2]

switch ($BumpType) {
    "major" { $Major++; $Minor = 0; $Patch = 0 }
    "minor" { $Minor++; $Patch = 0 }
    "patch" { $Patch++ }
}

$NewVersion = "$Major.$Minor.$Patch"

Write-Host "Bumping version: $Current -> $NewVersion"
if ($DryRun) {
    Write-Host "[DRY RUN] No files will be modified." -ForegroundColor Yellow
}

# 遍历文件列表并更新
foreach ($fileEntry in $Config.files) {
    $relPath = $fileEntry.path
    $filePath = Join-Path $RootDir $relPath

    if (-not (Test-Path $filePath)) {
        Write-Host "  SKIP: $relPath (not found)" -ForegroundColor DarkGray
        continue
    }

    if ($DryRun) {
        Write-Host "  WOULD UPDATE: $relPath ($Current -> $NewVersion)" -ForegroundColor Cyan
        continue
    }

    $content = Get-Content $filePath -Raw -Encoding UTF8

    if ($fileEntry.PSObject.Properties["linePattern"]) {
        # YAML 风格（SKILL.md 的 version: 行）
        $pattern = $fileEntry.linePattern
        $content = $content -replace "($pattern) `"$Current`"", "`$1 `"$NewVersion`""
    } else {
        # JSON 风格
        $content = $content -replace "`"version`": `"$Current`"", "`"version`": `"$NewVersion`""
    }

    [System.IO.File]::WriteAllText($filePath, $content, [System.Text.UTF8Encoding]::new($false))
    Write-Host "  UPDATED: $relPath" -ForegroundColor Green
}

# 更新 .version-bump.json 本身
if (-not $DryRun) {
    $content = Get-Content $ConfigPath -Raw -Encoding UTF8
    $content = $content -replace "`"currentVersion`": `"$Current`"", "`"currentVersion`": `"$NewVersion`""
    [System.IO.File]::WriteAllText($ConfigPath, $content, [System.Text.UTF8Encoding]::new($false))
    Write-Host "  UPDATED: .version-bump.json" -ForegroundColor Green
}

Write-Host ""
Write-Host "Version bump complete: $Current -> $NewVersion" -ForegroundColor Green
