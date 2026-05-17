param(
    [string]$PlanDir = "PLAN"
)

$ErrorActionPreference = "Stop"
$root = (Get-Location).Path
$scriptPath = $MyInvocation.MyCommand.Path
$newScript = Join-Path (Split-Path -Parent $scriptPath) "dev-flow-new.ps1"
$files = Get-ChildItem -Path $PlanDir -Filter "*-flow-state.md" -File -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending

if (-not $files) {
    Write-Output "No dev-flow state files found in $PlanDir."
    Write-Output "Start one with:"
    Write-Output "  powershell -ExecutionPolicy Bypass -File `"$newScript`" -Name `"feature-name`""
    exit 0
}

$latest = $files[0]
Write-Output "Latest dev-flow state:"
Write-Output "  $($latest.FullName)"
Write-Output ""
$phaseLines = Get-Content $latest.FullName | Select-String -Pattern "^\| (0[1-9]|08b|1[0-2]) \|" | ForEach-Object { $_.Line }
if (-not $phaseLines) {
    throw "Latest flow-state is not using the current dev-flow evidence template: $($latest.FullName). Create a new flow-state with dev-flow-new.ps1."
}
$phaseLines | ForEach-Object { Write-Output $_ }

$next = $phaseLines | Where-Object { $_ -match "\| pending \|" } | Select-Object -First 1
if ($next) {
    $parts = $next.Split("|") | ForEach-Object { $_.Trim() }
    Write-Output ""
    Write-Output "Next phase: $($parts[1]) $($parts[2])"
} else {
    Write-Output ""
    Write-Output "Next phase: none, all tracked phases are non-pending."
}
