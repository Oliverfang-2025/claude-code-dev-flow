$ErrorActionPreference = "Stop"

$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$base = Split-Path -Parent $scriptRoot
$entry = Join-Path $base "skills\dev-flow\SKILL.md"

$required = @(
    $entry,
    "$base\state\flow-state.md",
    "$base\phases\_common.md",
    "$base\phases\01-design.md",
    "$base\phases\02-review.md",
    "$base\phases\03-test-doc.md",
    "$base\phases\04-plan.md",
    "$base\phases\05-worktree.md",
    "$base\phases\06-implement.md",
    "$base\phases\07-code-review.md",
    "$base\phases\08-e2e.md",
    "$base\phases\08b-verify.md",
    "$base\phases\09-merge-verify.md",
    "$base\phases\10-commit.md",
    "$base\phases\11-update.md",
    "$base\phases\12-submit-learnings.md",
    "$base\scripts\doctor.ps1",
    "$base\scripts\dev-flow-status.ps1",
    "$base\scripts\dev-flow-new.ps1",
    "$base\scripts\dev-flow-set-phase.ps1",
    "$base\scripts\dev-flow-log.ps1",
    "$base\scripts\dev-flow-summary.ps1",
    "$base\scripts\dev-flow-verify.ps1"
)

foreach ($path in $required) {
    if (-not (Test-Path $path)) {
        throw "Missing required file: $path"
    }
}

$phaseCount = (Get-ChildItem "$base\phases" -Filter "*.md" -File |
    Where-Object { $_.Name -ne "_common.md" } |
    Measure-Object).Count
if ($phaseCount -ne 13) {
    throw "Expected 13 phase files, found $phaseCount"
}

$badBom = @()
Get-ChildItem $base -Recurse -File | ForEach-Object {
    $bytes = [System.IO.File]::ReadAllBytes($_.FullName)
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) {
        $badBom += $_.FullName
    }
}
if ($badBom.Count -gt 0) {
    Write-Output "WARN UTF-8 BOM files found: $($badBom.Count)"
    $badBom | Select-Object -First 20 | ForEach-Object { Write-Output "WARN BOM: $_" }
}

function Assert-FileContains([string]$Path, [string]$Pattern, [string]$Label) {
    $text = Get-Content $Path -Raw -Encoding UTF8
    if ($text -notmatch $Pattern) {
        throw "Missing ${Label} in ${Path}"
    }
    Write-Output "OK ${Label}"
}

function Assert-FileNotContains([string]$Path, [string]$Pattern, [string]$Label) {
    $text = Get-Content $Path -Raw -Encoding UTF8
    if ($text -match $Pattern) {
        throw "Unexpected ${Label} in ${Path}"
    }
    Write-Output "OK no ${Label}"
}

$skillText = Get-Content $entry -Raw -Encoding UTF8
$quickLine = ($skillText -split "\r?\n") | Where-Object { $_ -like "| **quick** |*" } | Select-Object -First 1
$standardLine = ($skillText -split "\r?\n") | Where-Object { $_ -like "| **standard** |*" } | Select-Object -First 1
$fullLine = ($skillText -split "\r?\n") | Where-Object { $_ -like "| **full** |*" } | Select-Object -First 1

if ($quickLine -notmatch "01" -or $quickLine -notmatch "04" -or $quickLine -notmatch "05" -or $quickLine -notmatch "06" -or $quickLine -notmatch "07" -or $quickLine -notmatch "10") {
    throw "Quick preset must keep design, plan, worktree, implement, review, and commit."
}
Write-Output "OK quick preset keeps lightweight design/plan/worktree path"

foreach ($line in @($standardLine, $fullLine)) {
    if ($line -notmatch "02" -or $line -notmatch "03" -or $line -notmatch "08b" -or $line -notmatch "09") {
        throw "Standard/full preset must include review, test-doc, verify, and merge-verify."
    }
}
Write-Output "OK standard/full presets include review, test-doc, verify, and merge-verify"

Assert-FileContains $entry "Evidence Contract" "evidence contract section"
Assert-FileContains $entry "No implementation without a failing test/probe" "implementation RED/baseline gate"
Assert-FileContains $entry "No bug fix without root-cause" "root-cause gate"
Assert-FileContains $entry "PowerShell Evidence Helpers" "PowerShell helper section"
Assert-FileContains "$base\state\flow-state.md" "Phase Status" "flow-state phase table"
Assert-FileContains "$base\state\flow-state.md" "RED GREEN Log" "flow-state RED/GREEN log"
Assert-FileContains "$base\state\flow-state.md" "Root Cause Log" "flow-state root-cause log"
Assert-FileContains "$base\phases\_common.md" "completed.*failed.*skipped.*必须有非空 evidence" "non-empty evidence rule"
Assert-FileContains "$base\phases\08-e2e.md" "/dev-flow:verify" "Phase 08 next step is verify"
Assert-FileNotContains "$base\phases\08-e2e.md" "建议下一步: /dev-flow:merge-verify" "Phase 08 direct merge-verify next step"
Assert-FileContains "$base\phases\09-merge-verify.md" "Phase 8b.*completed" "Phase 09 requires Phase 08b"
Assert-FileContains "$base\scripts\dev-flow-set-phase.ps1" "requires non-empty -Evidence" "set-phase evidence enforcement"
Assert-FileContains "$base\scripts\dev-flow-log.ps1" "redgreen" "log script RED/GREEN support"

Write-Output "dev-flow verified."
Write-Output "Phase files: $phaseCount"
if ($badBom.Count -gt 0) {
    Write-Output "UTF-8 BOM warnings: $($badBom.Count)"
} else {
    Write-Output "UTF-8 BOM: none"
}
