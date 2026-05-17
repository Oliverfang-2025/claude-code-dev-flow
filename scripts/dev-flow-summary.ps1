param(
    [string]$StateFile
)

$ErrorActionPreference = "Stop"

function Get-LatestStateFile {
    $file = Get-ChildItem -Path "PLAN" -Filter "*-flow-state.md" -File -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending |
        Select-Object -First 1
    if (-not $file) { throw "No flow-state file found. Create one with dev-flow-new.ps1." }
    return $file.FullName
}

if ([string]::IsNullOrWhiteSpace($StateFile)) {
    $StateFile = Get-LatestStateFile
}
if (-not (Test-Path $StateFile)) {
    throw "State file not found: $StateFile"
}

$lines = Get-Content $StateFile
$flowId = ($lines | Select-String -Pattern "^> flow-id:" | Select-Object -First 1).Line -replace "^> flow-id:\s*", ""
$name = ($lines | Select-String -Pattern "^> name:" | Select-Object -First 1).Line -replace "^> name:\s*", ""
if ([string]::IsNullOrWhiteSpace($name)) {
    $name = ($lines | Select-String -Pattern "^# Dev-Flow 状态追踪:" | Select-Object -First 1).Line -replace "^# Dev-Flow 状态追踪:\s*", ""
}
function Get-TableRowsFromSection([string[]]$allLines, [string]$sectionName, [string]$rowPattern) {
    $rows = New-Object System.Collections.Generic.List[string]
    $inSection = $false
    foreach ($line in $allLines) {
        if ($line -eq "## $sectionName") {
            $inSection = $true
            continue
        }
        if ($inSection -and $line.StartsWith("## ")) {
            break
        }
        if ($inSection -and $line -match $rowPattern) {
            $rows.Add($line)
        }
    }
    return $rows
}

$phaseRows = Get-TableRowsFromSection $lines "Phase Status" "^\| (0[1-9]|08b|1[0-2]) \|"
if (-not $phaseRows) {
    throw "Flow-state is not using the current dev-flow evidence template: $StateFile"
}

function Get-SectionRows([string[]]$allLines, [string]$sectionName) {
    $rows = New-Object System.Collections.Generic.List[string]
    $inSection = $false
    foreach ($line in $allLines) {
        if ($line -eq "## $sectionName") {
            $inSection = $true
            continue
        }
        if ($inSection -and $line.StartsWith("## ")) {
            break
        }
        if ($inSection -and $line -match "^\| 20[0-9]{2}-") {
            $rows.Add($line)
        }
    }
    return $rows
}

$verificationRows = Get-SectionRows $lines "Verification Log"
$redGreenRows = Get-SectionRows $lines "RED GREEN Log"
$rootCauseRows = Get-SectionRows $lines "Root Cause Log"
$reviewRows = Get-SectionRows $lines "Review Log"
$waiverRows = Get-SectionRows $lines "Gate Waiver Log"
$learningRows = Get-SectionRows $lines "Learning Log"

Write-Output "Dev-Flow Summary"
Write-Output "Flow: $flowId"
Write-Output "Name: $name"
Write-Output ""
Write-Output "Phase Status:"
$phaseRows | ForEach-Object { Write-Output $_ }
Write-Output ""
Write-Output "Recent Verification:"
$verificationRows | Select-Object -Last 10 | ForEach-Object { Write-Output $_ }
Write-Output ""
Write-Output "Recent RED/GREEN:"
$redGreenRows | Select-Object -Last 10 | ForEach-Object { Write-Output $_ }
Write-Output ""
Write-Output "Recent Root Cause:"
$rootCauseRows | Select-Object -Last 10 | ForEach-Object { Write-Output $_ }
Write-Output ""
Write-Output "Recent Review:"
$reviewRows | Select-Object -Last 10 | ForEach-Object { Write-Output $_ }
Write-Output ""
Write-Output "Recent Gate Waivers:"
$waiverRows | Select-Object -Last 10 | ForEach-Object { Write-Output $_ }
Write-Output ""
Write-Output "Recent Learning:"
$learningRows | Select-Object -Last 10 | ForEach-Object { Write-Output $_ }
