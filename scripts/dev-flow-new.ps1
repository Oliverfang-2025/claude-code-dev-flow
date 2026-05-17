param(
    [Parameter(Mandatory = $true)]
    [string]$Name,
    [ValidateSet("quick", "standard", "full")]
    [string]$Preset = "full",
    [string]$PlanDir = "PLAN"
)

$ErrorActionPreference = "Stop"

function Convert-ToSlug([string]$value) {
    $slug = $value.Trim().ToLowerInvariant()
    $slug = $slug -replace "[^a-z0-9\u4e00-\u9fa5]+", "-"
    $slug = $slug.Trim("-")
    if ([string]::IsNullOrWhiteSpace($slug)) { return "flow" }
    if ($slug.Length -gt 40) { return $slug.Substring(0, 40).Trim("-") }
    return $slug
}

New-Item -ItemType Directory -Force -Path $PlanDir | Out-Null

$date = Get-Date -Format "yyyyMMdd"
$existing = Get-ChildItem -Path $PlanDir -Filter "$date`_*-flow-state.md" -File -ErrorAction SilentlyContinue
$seq = "{0:D2}" -f (($existing | Measure-Object).Count + 1)
$slug = Convert-ToSlug $Name
$flowId = "$date`_$seq`_$slug"
$target = Join-Path $PlanDir "$flowId-flow-state.md"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$skillRoot = Split-Path -Parent $scriptRoot
$templatePath = Join-Path $skillRoot "state\flow-state.md"

$content = Get-Content $templatePath -Raw -Encoding UTF8
$content = $content.Replace("{YYYYMMDD_NN_short-name}", $flowId)
$content = $content.Replace("{YYYYMMDD_NN}", $flowId)
$content = $content.Replace("{功能名称}", $Name)
$content = $content.Replace("{YYYY-MM-DD HH:mm:ss}", (Get-Date -Format "yyyy-MM-dd HH:mm:ss"))
$content = $content.Replace("{日期}", (Get-Date -Format "yyyy-MM-dd HH:mm:ss"))
$content = $content.Replace("{quick|standard|full}", $Preset)

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText((Resolve-Path $PlanDir).Path + [System.IO.Path]::DirectorySeparatorChar + "$flowId-flow-state.md", $content, $utf8NoBom)

Write-Output $target
