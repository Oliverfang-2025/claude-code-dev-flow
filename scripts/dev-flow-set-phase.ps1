param(
    [string]$StateFile,
    [Parameter(Mandatory = $true)]
    [ValidateSet("1", "01", "2", "02", "3", "03", "4", "04", "5", "05", "6", "06", "7", "07", "8", "08", "08b", "9", "09", "10", "11", "12")]
    [string]$Phase,
    [Parameter(Mandatory = $true)]
    [ValidateSet("pending", "in_progress", "completed", "failed", "skipped")]
    [string]$Status,
    [string]$Evidence = "",
    [string]$PlanDir = "PLAN",
    [string]$Branch = ""
)

$ErrorActionPreference = "Stop"

function Test-PythonCommand([string[]]$Command) {
    if ($Command.Count -eq 0) { return $false }
    $exe = $Command[0]
    $prefixArgs = @()
    if ($Command.Count -gt 1) {
        $prefixArgs = $Command[1..($Command.Count - 1)]
    }
    & $exe @prefixArgs --version *> $null
    return $LASTEXITCODE -eq 0
}

function Find-Python {
    if (-not [string]::IsNullOrWhiteSpace($env:DEVFLOW_PYTHON)) {
        $candidate = @($env:DEVFLOW_PYTHON)
        if (Test-PythonCommand $candidate) { return $candidate }
    }

    foreach ($candidate in @("python3", "python")) {
        $python = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($python) {
            $command = @($python.Source)
            if (Test-PythonCommand $command) { return $command }
        }
    }

    $pyLauncher = Get-Command "py" -ErrorAction SilentlyContinue
    if ($pyLauncher) {
        $python = @($pyLauncher.Source, "-3")
        if (Test-PythonCommand $python) { return $python }
    }

    throw "Python 3 is required to update dev-flow state."
}

$terminalStatuses = @("completed", "failed", "skipped")
if ($terminalStatuses -contains $Status -and [string]::IsNullOrWhiteSpace($Evidence)) {
    throw "Phase status '$Status' requires non-empty -Evidence."
}

$ScriptPath = Join-Path $PSScriptRoot "dev_flow_state.py"
$Arguments = @(
    $ScriptPath,
    "update-phase",
    "--phase", $Phase,
    "--status", $Status,
    "--plan-dir", $PlanDir
)

if (-not [string]::IsNullOrWhiteSpace($StateFile)) {
    $Arguments += @("--state-file", $StateFile)
}
if (-not [string]::IsNullOrWhiteSpace($Evidence)) {
    $Arguments += @("--evidence", $Evidence)
}
if (-not [string]::IsNullOrWhiteSpace($Branch)) {
    $Arguments += @("--branch", $Branch)
}

$Python = @(Find-Python)
$PythonExe = $Python[0]
$PythonPrefixArgs = @()
if ($Python.Count -gt 1) {
    $PythonPrefixArgs = $Python[1..($Python.Count - 1)]
}

& $PythonExe @PythonPrefixArgs @Arguments
exit $LASTEXITCODE
