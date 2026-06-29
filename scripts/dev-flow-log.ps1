param(
    [string]$StateFile,
    [Parameter(Mandatory = $true)]
    [ValidateSet("verification", "redgreen", "rootcause", "review", "waiver", "learning")]
    [string]$Type,
    [string]$Command = "",
    [string]$Result = "",
    [string]$Note = "",
    [string]$Task = "",
    [string]$Red = "",
    [string]$Green = "",
    [string]$Issue = "",
    [string]$Layer = "",
    [string]$Evidence = "",
    [string]$Fix = "",
    [string]$Phase = "",
    [string]$Gate = "",
    [string]$Reason = "",
    [string]$Risk = "",
    [string]$ReviewType = "",
    [int]$Critical = 0,
    [int]$Important = 0,
    [int]$Minor = 0,
    [string]$Learning = "",
    [string]$Target = ""
)

$ErrorActionPreference = "Stop"

function Get-LatestStateFile {
    $file = Get-ChildItem -Path "PLAN" -Filter "*-flow-state.md" -File -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    if (-not $file) { throw "No flow-state file found. Create one with dev-flow-new.ps1." }
    return $file.FullName
}

function Add-SectionRow([string]$content, [string]$section, [string]$row) {
    $sectionPattern = "(?ms)(## $([regex]::Escape($section))\r?\n.*?)(?=\r?\n## |\z)"
    $match = [regex]::Match($content, $sectionPattern)
    if (-not $match.Success) {
        throw "Section not found: ## $section. Use the current flow-state template."
    }
    $sectionText = $match.Groups[1].Value.TrimEnd()
    $newSection = $sectionText + [Environment]::NewLine + $row + [Environment]::NewLine
    return $content.Substring(0, $match.Index) + $newSection + $content.Substring($match.Index + $match.Length)
}

if ([string]::IsNullOrWhiteSpace($StateFile)) {
    $StateFile = Get-LatestStateFile
}
if (-not (Test-Path $StateFile)) {
    throw "State file not found: $StateFile"
}

$time = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$content = Get-Content $StateFile -Raw

switch ($Type) {
    "verification" {
        if ([string]::IsNullOrWhiteSpace($Command)) { throw "Verification log requires -Command." }
        if ([string]::IsNullOrWhiteSpace($Result)) { throw "Verification log requires -Result." }
        $row = "| $time | $Command | $Result | $Note |"
        $content = Add-SectionRow $content "Verification Log" $row
    }
    "redgreen" {
        if ([string]::IsNullOrWhiteSpace($Task)) { throw "RED/GREEN log requires -Task." }
        if ([string]::IsNullOrWhiteSpace($Red)) { throw "RED/GREEN log requires -Red." }
        if ([string]::IsNullOrWhiteSpace($Green)) { throw "RED/GREEN log requires -Green." }
        $row = "| $time | $Task | $Red | $Green | $Note |"
        $content = Add-SectionRow $content "RED GREEN Log" $row
    }
    "rootcause" {
        if ([string]::IsNullOrWhiteSpace($Issue)) { throw "Root-cause log requires -Issue." }
        if ([string]::IsNullOrWhiteSpace($Layer)) { throw "Root-cause log requires -Layer." }
        if ([string]::IsNullOrWhiteSpace($Evidence)) { throw "Root-cause log requires -Evidence." }
        if ([string]::IsNullOrWhiteSpace($Fix)) { throw "Root-cause log requires -Fix." }
        $row = "| $time | $Issue | $Layer | $Evidence | $Fix |"
        $content = Add-SectionRow $content "Root Cause Log" $row
    }
    "review" {
        if ([string]::IsNullOrWhiteSpace($ReviewType)) { $ReviewType = "code" }
        if ([string]::IsNullOrWhiteSpace($Result)) { $Result = "recorded" }
        $row = "| $time | $ReviewType | $Critical | $Important | $Minor | $Result |"
        $content = Add-SectionRow $content "Review Log" $row
    }
    "waiver" {
        if ([string]::IsNullOrWhiteSpace($Phase)) { throw "Gate waiver log requires -Phase." }
        if ([string]::IsNullOrWhiteSpace($Gate)) { throw "Gate waiver log requires -Gate." }
        if ([string]::IsNullOrWhiteSpace($Reason)) { throw "Gate waiver log requires -Reason." }
        if ([string]::IsNullOrWhiteSpace($Risk)) { throw "Gate waiver log requires -Risk." }
        $row = "| $time | $Phase | $Gate | $Reason | $Risk |"
        $content = Add-SectionRow $content "Gate Waiver Log" $row
    }
    "learning" {
        if ([string]::IsNullOrWhiteSpace($Learning)) { $Learning = $Note }
        if ([string]::IsNullOrWhiteSpace($Learning)) { throw "Learning log requires -Learning or -Note." }
        $row = "| $time | $Learning | $Target |"
        $content = Add-SectionRow $content "Learning Log" $row
    }
}

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText((Resolve-Path $StateFile).Path, $content, $utf8NoBom)

Write-Output "Logged $Type entry"
Write-Output "State: $StateFile"
