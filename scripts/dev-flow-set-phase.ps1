param(
    [string]$StateFile,
    [Parameter(Mandatory = $true)]
    [ValidateSet("1", "01", "2", "02", "3", "03", "4", "04", "5", "05", "6", "06", "7", "07", "8", "08", "08b", "9", "09", "10", "11", "12")]
    [string]$Phase,
    [Parameter(Mandatory = $true)]
    [ValidateSet("pending", "in_progress", "completed", "failed", "skipped")]
    [string]$Status,
    [string]$Evidence = ""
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

if (($Status -eq "completed" -or $Status -eq "failed" -or $Status -eq "skipped") -and [string]::IsNullOrWhiteSpace($Evidence)) {
    throw "Phase status '$Status' requires non-empty -Evidence. Record the command/result, blocker, or Oliver-visible skip reason."
}

if ($Status -eq "skipped" -and $Evidence -notmatch "(?i)risk|风险|Oliver|accepted|接受|blocker|阻塞|not applicable|不适用") {
    throw "Skipped phases require evidence that names the reason and visible risk/acceptance."
}

$phaseKeys = @{
    "1" = "01"; "01" = "01"
    "2" = "02"; "02" = "02"
    "3" = "03"; "03" = "03"
    "4" = "04"; "04" = "04"
    "5" = "05"; "05" = "05"
    "6" = "06"; "06" = "06"
    "7" = "07"; "07" = "07"
    "8" = "08"; "08" = "08"
    "08b" = "08b"
    "9" = "09"; "09" = "09"
    "10" = "10"
    "11" = "11"
    "12" = "12"
}

$phaseNames = @{
    "01" = "Design"
    "02" = "Design Review"
    "03" = "Test Plan"
    "04" = "Implementation Plan"
    "05" = "Worktree"
    "06" = "Implement"
    "07" = "Code Review"
    "08" = "E2E"
    "08b" = "Business Closure Verify"
    "09" = "Merge Verify"
    "10" = "Commit"
    "11" = "Toolkit Update"
    "12" = "Learning Capture"
}

$phaseText = $phaseKeys[$Phase]
$updated = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$replacement = "| $phaseText | $($phaseNames[$phaseText]) | $Status | $Evidence | $updated |"

$content = Get-Content $StateFile -Raw
$pattern = "(?m)^\| $phaseText \| [^|]+ \| [^|]+ \| [^|]* \| [^|]* \|$"
if ($content -notmatch $pattern) {
    throw "Phase row not found for phase $phaseText in $StateFile. Use the current flow-state template."
}

$content = [regex]::Replace($content, $pattern, [System.Text.RegularExpressions.MatchEvaluator]{ param($m) $replacement }, 1)
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText((Resolve-Path $StateFile).Path, $content, $utf8NoBom)

Write-Output "Updated phase $phaseText -> $Status"
Write-Output "State: $StateFile"
