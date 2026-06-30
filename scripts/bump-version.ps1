# bump-version.ps1 — Multi-file version sync for dev-flow (Windows PowerShell)
# Usage: powershell -ExecutionPolicy Bypass -File scripts/bump-version.ps1 [major|minor|patch] [-DryRun] [-SyncCurrent] [-ValidateOnly|--validate-only]
$ErrorActionPreference = "Stop"

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptDir
$ConfigPath = Join-Path $RootDir ".version-bump.json"
$Utf8NoBom = [System.Text.UTF8Encoding]::new($false, $true)
$Utf8NoBomWriter = [System.Text.UTF8Encoding]::new($false)

# 解析参数
$BumpType = "patch"
$DryRun = $false
$SyncCurrent = $false
$ValidateOnly = $false
$Usage = "Usage: bump-version.ps1 [major|minor|patch] [-DryRun|--dry-run] [-SyncCurrent|--sync-current] [-ValidateOnly|--validate-only]"

foreach ($arg in $args) {
    switch ($arg) {
        { $_ -in "major", "minor", "patch" } { $BumpType = $_ }
        { $_ -in "-DryRun", "--dry-run" } { $DryRun = $true }
        { $_ -in "-SyncCurrent", "--sync-current" } { $SyncCurrent = $true }
        { $_ -in "-ValidateOnly", "--validate-only" } { $ValidateOnly = $true }
        default {
            Write-Host "ERROR: Unknown argument: $arg" -ForegroundColor Red
            Write-Host $Usage -ForegroundColor Yellow
            exit 1
        }
    }
}

if (-not (Test-Path $ConfigPath)) {
    Write-Host "ERROR: .version-bump.json not found at $ConfigPath" -ForegroundColor Red
    exit 1
}

function Read-Utf8File($Path) {
    return [System.IO.File]::ReadAllText((Resolve-Path $Path).Path, $Utf8NoBom)
}

function Write-Utf8File($Path, $Text) {
    [System.IO.File]::WriteAllText($Path, $Text, $Utf8NoBomWriter)
}

function Fail($Message) {
    Write-Host "ERROR: $Message" -ForegroundColor Red
    exit 1
}

function Load-Config {
    try {
        return (Read-Utf8File $ConfigPath | ConvertFrom-Json)
    } catch {
        Fail "could not parse .version-bump.json: $($_.Exception.Message)"
    }
}

function Get-EntryVersion($Entry) {
    $relPath = $Entry.path
    $filePath = Join-Path $RootDir $relPath
    if (-not (Test-Path $filePath)) {
        Fail "$relPath listed in .version-bump.json but file is missing"
    }
    $content = Read-Utf8File $filePath
    if ($Entry.PSObject.Properties["linePattern"]) {
        $pattern = "(?m)$($Entry.linePattern)\s+`"?([^`"\s]+)`"?"
        $match = [regex]::Match($content, $pattern)
        if (-not $match.Success) {
            Fail "$relPath has no version line matching '$($Entry.linePattern)'"
        }
        return $match.Groups[1].Value
    }
    try {
        $json = $content | ConvertFrom-Json
    } catch {
        Fail "$relPath is not valid JSON: $($_.Exception.Message)"
    }
    $field = if ($Entry.field) { $Entry.field } else { "version" }
    if (-not $json.PSObject.Properties[$field]) {
        Fail "$relPath missing JSON field '$field'"
    }
    return [string]$json.$field
}

function Set-EntryVersion($Entry, $OldVersion, $NewVersion) {
    $relPath = $Entry.path
    $filePath = Join-Path $RootDir $relPath
    $content = Read-Utf8File $filePath
    if ($Entry.PSObject.Properties["linePattern"]) {
        $pattern = "(?m)($($Entry.linePattern))\s+`"?$([regex]::Escape($OldVersion))`"?"
        $updated = [regex]::Replace($content, $pattern, "`$1 `"$NewVersion`"", 1)
    } else {
        $field = if ($Entry.field) { $Entry.field } else { "version" }
        $pattern = "(`"$([regex]::Escape($field))`"\s*:\s*)`"$([regex]::Escape($OldVersion))`""
        $updated = [regex]::Replace($content, $pattern, "`$1`"$NewVersion`"", 1)
    }
    if ($updated -eq $content) {
        Fail "$relPath did not contain expected version $OldVersion; aborting"
    }
    Write-Utf8File $filePath $updated
}

function Test-VersionState($Config, $ExpectedVersion) {
    $failures = @()
    foreach ($entry in $Config.files) {
        $actual = Get-EntryVersion $entry
        if ($actual -ne $ExpectedVersion) {
            $failures += "$($entry.path): expected $ExpectedVersion, found $actual"
        }
    }
    if ($failures.Count -gt 0) {
        Write-Host "Version validation failed:" -ForegroundColor Red
        foreach ($failure in $failures) {
            Write-Host "  $failure" -ForegroundColor Red
        }
        exit 1
    }
}

function Get-BumpedVersion($Current, $Kind) {
    $parts = $Current.Split(".")
    if ($parts.Count -ne 3) { Fail "invalid currentVersion: $Current" }
    $major = [int]$parts[0]
    $minor = [int]$parts[1]
    $patch = [int]$parts[2]
    switch ($Kind) {
        "major" { return "$($major + 1).0.0" }
        "minor" { return "$major.$($minor + 1).0" }
        "patch" { return "$major.$minor.$($patch + 1)" }
        default { Fail "Usage: bump-version.ps1 [major|minor|patch] [-DryRun] [-SyncCurrent]" }
    }
}

$Config = Load-Config
$Current = [string]$Config.currentVersion
if (-not $Current) { Fail "currentVersion missing in .version-bump.json" }
if (-not $Config.files -or $Config.files.Count -eq 0) { Fail "no files listed in .version-bump.json" }

if ($ValidateOnly) {
    Test-VersionState $Config $Current
    Write-Host "Version validation passed: $Current" -ForegroundColor Green
    exit 0
}

if ($SyncCurrent) {
    $NewVersion = $Current
    Write-Host "Syncing version entries to currentVersion: $NewVersion"
} else {
    Test-VersionState $Config $Current
    $NewVersion = Get-BumpedVersion $Current $BumpType
    Write-Host "Bumping version: $Current -> $NewVersion"
}

if ($DryRun) {
    Write-Host "[DRY RUN] No files will be modified." -ForegroundColor Yellow
    foreach ($entry in $Config.files) {
        Write-Host "  WOULD UPDATE: $($entry.path) ($Current -> $NewVersion)" -ForegroundColor Cyan
    }
    exit 0
}

foreach ($entry in $Config.files) {
    $actual = Get-EntryVersion $entry
    if ($actual -eq $NewVersion) {
        Write-Host "  OK: $($entry.path) ($NewVersion)" -ForegroundColor DarkGray
        continue
    }
    $expectedOld = if ($SyncCurrent) { $actual } else { $Current }
    Set-EntryVersion $entry $expectedOld $NewVersion
    Write-Host "  UPDATED: $($entry.path) ($actual -> $NewVersion)" -ForegroundColor Green
}

if (-not $SyncCurrent) {
    $Config.currentVersion = $NewVersion
    Write-Utf8File $ConfigPath (($Config | ConvertTo-Json -Depth 10) + "`n")
    Write-Host "  UPDATED: .version-bump.json" -ForegroundColor Green
}

$ConfigAfter = Load-Config
Test-VersionState $ConfigAfter $NewVersion
if ([string]$ConfigAfter.currentVersion -ne $NewVersion) {
    Fail ".version-bump.json currentVersion did not update to $NewVersion"
}

Write-Host ""
Write-Host "Version sync complete: $Current -> $NewVersion" -ForegroundColor Green
