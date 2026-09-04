#!/usr/bin/env bash
# dev-flow 需求池：初始化（幂等复制模板套件到项目 requirements/）
# 用法（在项目根执行）: bash .claude/skills/dev-flow/modules/requirements/init-pool.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REQ_DIR="$PWD/requirements"

if [ -d "$REQ_DIR/_meta" ]; then
  echo "需求池已存在：$REQ_DIR（跳过初始化）"
  exit 0
fi

mkdir -p "$REQ_DIR"
cp "$SCRIPT_DIR/README.md" "$REQ_DIR/README.md"
mkdir -p "$REQ_DIR/_meta" "$REQ_DIR/_template" "$REQ_DIR/_archive"
cp "$SCRIPT_DIR/_meta/schema.md" "$REQ_DIR/_meta/schema.md"
cp "$SCRIPT_DIR/_meta/next-id.txt" "$REQ_DIR/_meta/next-id.txt"
cp "$SCRIPT_DIR/_template/PRD.md" "$REQ_DIR/_template/PRD.md"
cp "$SCRIPT_DIR/_template/STATUS.md" "$REQ_DIR/_template/STATUS.md"
: > "$REQ_DIR/_archive/.gitkeep"

echo "需求池已初始化：$REQ_DIR"
echo "下一步：bash $SCRIPT_DIR/new-requirement.sh \"<标题>\""
