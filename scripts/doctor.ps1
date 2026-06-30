param(
    [string]$Config = "",
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$RemainingArgs
)

$ErrorActionPreference = "Stop"

$ScriptPath = Join-Path $PSScriptRoot "dev_flow_doctor.py"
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
        $command = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($command) {
            $python = @($command.Source)
            if (Test-PythonCommand $python) { return $python }
        }
    }

    $pyLauncher = Get-Command "py" -ErrorAction SilentlyContinue
    if ($pyLauncher) {
        $python = @($pyLauncher.Source, "-3")
        if (Test-PythonCommand $python) { return $python }
    }

    throw "Python 3 is required to run dev-flow doctor."
}

$Arguments = @($ScriptPath)
if (-not [string]::IsNullOrWhiteSpace($Config)) {
    $Arguments += @("--config", $Config)
}
if ($RemainingArgs) {
    $Arguments += $RemainingArgs
}

$Python = @(Find-Python)
$PythonExe = $Python[0]
$PythonPrefixArgs = @()
if ($Python.Count -gt 1) {
    $PythonPrefixArgs = $Python[1..($Python.Count - 1)]
}

& $PythonExe @PythonPrefixArgs @Arguments
exit $LASTEXITCODE
