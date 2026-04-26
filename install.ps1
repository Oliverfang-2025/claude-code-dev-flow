$ErrorActionPreference = "Stop"

$SkillName = "dev-flow"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Determine target directory
if ((Test-Path "CLAUDE.md") -or (Test-Path ".claude\settings.json")) {
    $Target = ".claude\skills\$SkillName"
    Write-Host "检测到项目目录，安装到 $Target"
} else {
    $Target = "$env:USERPROFILE\.claude\skills\$SkillName"
    if (-not (Test-Path "$env:USERPROFILE\.claude")) {
        New-Item -ItemType Directory -Path "$env:USERPROFILE\.claude" -Force | Out-Null
    }
    Write-Host "未检测到项目目录，安装到全局 $Target"
}

# Create target directories
New-Item -ItemType Directory -Force -Path "$Target\phases" | Out-Null
New-Item -ItemType Directory -Force -Path "$Target\prompts" | Out-Null
New-Item -ItemType Directory -Force -Path "$Target\state" | Out-Null

# Determine commands target (commands go to .claude/commands/, not .claude/skills/)
if ((Test-Path "CLAUDE.md") -or (Test-Path ".claude\settings.json")) {
    $CmdTarget = ".claude\commands\dev-flow"
} else {
    $CmdTarget = "$env:USERPROFILE\.claude\commands\dev-flow"
}
New-Item -ItemType Directory -Force -Path $CmdTarget | Out-Null

# Copy skill files
Copy-Item "$ScriptDir\SKILL.md" "$Target\" -Force
Copy-Item "$ScriptDir\phases\*.md" "$Target\phases\" -Force
Copy-Item "$ScriptDir\prompts\*.md" "$Target\prompts\" -Force

# Copy state files — protect local data files from overwrite
# flow-state.md is a pure template, always overwrite
Copy-Item "$ScriptDir\state\flow-state.md" "$Target\state\" -Force

# learnings.md and metrics.md: only copy if not already present
@("learnings.md", "metrics.md") | ForEach-Object {
    $srcFile = Join-Path "$ScriptDir\state" $_
    $dstFile = Join-Path "$Target\state" $_
    if ((Test-Path $dstFile) -and ((Get-Item $dstFile).Length -gt 200)) {
        # File exists and has real content (>200 bytes = not just template)
        Write-Host "  [保护] 保留本地数据: state/$_"
    } else {
        Copy-Item $srcFile $dstFile -Force
    }
}

# Copy command files (for /dev-flow:* slash command registration)
if (Test-Path "$ScriptDir\commands") {
    Copy-Item "$ScriptDir\commands\*.md" "$CmdTarget\" -Force
    Write-Host "  Commands -> $CmdTarget\"
}

# Record version
$versionLine = Select-String -Path "$ScriptDir\SKILL.md" -Pattern 'version:' | Select-Object -First 1
$version = if ($versionLine.Line -match '"([^"]+)"') { $Matches[1] } else { "unknown" }

$versionObj = @{
    installedVersion = $version
    installedAt = (Get-Date -Format "o")
} | ConvertTo-Json

[System.IO.File]::WriteAllText(
    "$Target\.version",
    $versionObj,
    [System.Text.UTF8Encoding]::new($false)
)

Write-Host ""
Write-Host "dev-flow v$version 安装完成 -> $Target"
Write-Host "  Commands -> $CmdTarget\"
Write-Host "  使用 /dev-flow:design {需求} 开始新任务"
Write-Host "  使用 /dev-flow 查看进度和可用命令"
Write-Host ""
Write-Host "可用命令:"
Write-Host "  /dev-flow:design {需求描述}    — 交互式产出设计文档"
Write-Host "  /dev-flow:review              — 专家组评审设计文档"
Write-Host "  /dev-flow:test-doc            — 产出全量测试文档"
Write-Host "  /dev-flow:plan                — 产出实施计划"
Write-Host "  /dev-flow:worktree            — 创建隔离 worktree"
Write-Host "  /dev-flow:implement           — 执行代码修改"
Write-Host "  /dev-flow:code-review         — 专家组代码评审"
Write-Host "  /dev-flow:e2e                 — 全量 E2E 测试"
Write-Host "  /dev-flow:merge-verify        — 合并 + 三轮验证"
Write-Host "  /dev-flow:commit              — Git 提交"
