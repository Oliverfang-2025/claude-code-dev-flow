#!/bin/bash
set -e

SKILL_NAME="dev-flow"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Determine target directory
if [ -f "CLAUDE.md" ] || [ -f ".claude/settings.json" ]; then
    echo "检测到项目目录，安装到 .claude/skills/${SKILL_NAME}/"
    TARGET=".claude/skills/${SKILL_NAME}"
else
    echo "未检测到项目目录，安装到全局 ~/.claude/skills/${SKILL_NAME}/"
    TARGET="$HOME/.claude/skills/${SKILL_NAME}"
fi

# Create target directories
mkdir -p "${TARGET}/phases"
mkdir -p "${TARGET}/prompts"
mkdir -p "${TARGET}/state"

# Determine commands target (commands go to .claude/commands/, not .claude/skills/)
if [ -f "CLAUDE.md" ] || [ -f ".claude/settings.json" ]; then
    CMD_TARGET=".claude/commands/dev-flow"
else
    CMD_TARGET="$HOME/.claude/commands/dev-flow"
fi
mkdir -p "${CMD_TARGET}"

# Copy skill files
cp "${SCRIPT_DIR}/SKILL.md" "${TARGET}/"
cp "${SCRIPT_DIR}/phases/"*.md "${TARGET}/phases/"
cp "${SCRIPT_DIR}/prompts/"*.md "${TARGET}/prompts/"

# Copy state files — protect local data files from overwrite
# flow-state.md is a pure template, always overwrite
cp "${SCRIPT_DIR}/state/flow-state.md" "${TARGET}/state/"

# learnings.md and metrics.md: only copy if not already present
for DATA_FILE in learnings.md metrics.md; do
    DST="${TARGET}/state/${DATA_FILE}"
    if [ -f "${DST}" ] && [ "$(wc -c < "${DST}")" -gt 200 ]; then
        # File exists and has real content (>200 bytes = not just template)
        echo "  [protect] 保留本地数据: state/${DATA_FILE}"
    else
        cp "${SCRIPT_DIR}/state/${DATA_FILE}" "${DST}"
    fi
done

# Copy command files (for /dev-flow:* slash command registration)
if [ -d "${SCRIPT_DIR}/commands" ]; then
    cp "${SCRIPT_DIR}/commands/"*.md "${CMD_TARGET}/"
    echo "  Commands -> ${CMD_TARGET}/"
fi

# Record version
VERSION=$(grep -m1 'version:' "${SCRIPT_DIR}/SKILL.md" | sed 's/.*: *"\(.*\)".*/\1/')
cat > "${TARGET}/.version" <<EOF
{"installedVersion": "${VERSION}", "installedAt": "$(date -Iseconds)"}
EOF

echo ""
echo "✓ dev-flow v${VERSION} 安装完成 → ${TARGET}"
echo "  Commands → ${CMD_TARGET}/"
echo "  使用 /dev-flow:design {需求} 开始新任务"
echo "  使用 /dev-flow 查看进度和可用命令"
echo ""
echo "可用命令:"
echo "  /dev-flow:design {需求描述}    — 交互式产出设计文档"
echo "  /dev-flow:review              — 专家组评审设计文档"
echo "  /dev-flow:test-doc            — 产出全量测试文档"
echo "  /dev-flow:plan                — 产出实施计划"
echo "  /dev-flow:worktree            — 创建隔离 worktree"
echo "  /dev-flow:implement           — 执行代码修改"
echo "  /dev-flow:code-review         — 专家组代码评审"
echo "  /dev-flow:e2e                 — 全量 E2E 测试"
echo "  /dev-flow:merge-verify        — 合并 + 三轮验证"
echo "  /dev-flow:commit              — Git 提交"
