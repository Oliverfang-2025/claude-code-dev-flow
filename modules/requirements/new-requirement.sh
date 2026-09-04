#!/usr/bin/env bash
# dev-flow 需求池：新增需求（原子 ID 分配 + 目录锁）
# 泛化自 OSAT-X 主仓统一需求池 v2 new-requirement.sh。
# 用法（在项目根执行）:
#   bash .claude/skills/dev-flow/modules/requirements/new-requirement.sh "<标题>" [EPIC|FEATURE|TASK|BUG] [P0|P1|P2] [父REQ或无] [DRAFT|AC_PENDING|READY] [英文slug]
set -euo pipefail

TITLE="${1:?用法: $0 \"<标题>\" [EPIC|FEATURE|TASK|BUG] [P0|P1|P2] [父REQ或无] [DRAFT|AC_PENDING|READY] [英文slug]}"
RAW_TYPE="${2:-FEATURE}"
PRIORITY="${3:-P1}"
PARENT="${4:-无}"
SPEC_STATUS="${5:-AC_PENDING}"
EXPLICIT_SLUG="${6:-}"

case "$RAW_TYPE" in
  EPIC|FEATURE|TASK|BUG) ITEM_TYPE="$RAW_TYPE" ;;
  需求) ITEM_TYPE="FEATURE" ;;
  bug) ITEM_TYPE="BUG" ;;
  *) echo "ERROR: 条目类型必须是 EPIC/FEATURE/TASK/BUG" >&2; exit 2 ;;
esac
case "$PRIORITY" in P0|P1|P2) ;; *) echo "ERROR: 优先级必须是 P0/P1/P2" >&2; exit 2 ;; esac
case "$SPEC_STATUS" in DRAFT|AC_PENDING|READY) ;; *) echo "ERROR: 初始规格状态必须是 DRAFT/AC_PENDING/READY" >&2; exit 2 ;; esac
if [ "$PARENT" != "无" ] && ! [[ "$PARENT" =~ ^REQ-[0-9]{3,}$ ]]; then
  echo "ERROR: 父需求必须是 REQ-NNN 或 无" >&2; exit 2
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REQ_DIR="$PWD/requirements"
META="$REQ_DIR/_meta"
LOCK="$REQ_DIR/.run.lock"
[ -d "$META" ] || { echo "ERROR: 需求池未初始化，先跑 bash \"$SCRIPT_DIR/init-pool.sh\"" >&2; exit 1; }

slug="$EXPLICIT_SLUG"
if [ -z "$slug" ]; then
  slug=$(printf '%s' "$TITLE" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]/-/g' | sed 's/--*/-/g' | sed 's/^-\|-$//g' | cut -c1-48)
fi
[ -z "$slug" ] && slug="requirement"
if ! [[ "$slug" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
  echo "ERROR: slug 必须是英文小写 kebab-case" >&2; exit 2
fi

if ! mkdir "$LOCK" 2>/dev/null; then
  owner="$(tr '\n' ' ' < "$LOCK/owner.txt" 2>/dev/null || true)"
  echo "ERROR: 全局锁被持有${owner:+ ($owner)}" >&2
  exit 1
fi
trap 'rm -f "$LOCK/owner.txt" 2>/dev/null; rmdir "$LOCK" 2>/dev/null || true' EXIT
NOW=$(date +%Y-%m-%dT%H:%M%z | sed 's/\([+-][0-9][0-9]\)\([0-9][0-9]\)$/\1:\2/')
USER_NAME="$(whoami 2>/dev/null || printf user)"
printf '%s\n' "$USER_NAME @ $NOW @ $$" > "$LOCK/owner.txt"

NEXT_RAW="$(tr -d '[:space:]' < "$META/next-id.txt")"
[[ "$NEXT_RAW" =~ ^[0-9]+$ ]] || { echo "ERROR: next-id.txt 非法" >&2; exit 1; }
ID_NUM=$((10#$NEXT_RAW))
ID="REQ-$(printf '%03d' "$ID_NUM")"
TARGET="$REQ_DIR/$ID-$slug"
[ ! -e "$TARGET" ] || { echo "ERROR: $TARGET 已存在" >&2; exit 1; }
if [ "$PARENT" != "无" ] && ! find "$REQ_DIR" -maxdepth 1 -type d -name "$PARENT-*" | grep -q .; then
  echo "ERROR: 父需求 $PARENT 不存在" >&2; exit 1
fi

mkdir "$TARGET" "$TARGET/logs"
cp "$SCRIPT_DIR/_template/PRD.md" "$TARGET/PRD.md"
cp "$SCRIPT_DIR/_template/STATUS.md" "$TARGET/STATUS.md"
: > "$TARGET/logs/.gitkeep"

case "$SPEC_STATUS" in
  DRAFT) SPEC_REASON="SPEC_DRAFTED" ;;
  AC_PENDING) SPEC_REASON="AC_PROPOSED" ;;
  READY) SPEC_REASON="SPEC_READY" ;;
esac

PYTHON=""
for candidate in python3 python py; do
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys' >/dev/null 2>&1; then PYTHON="$candidate"; break; fi
done
[ -n "$PYTHON" ] || { echo "ERROR: 未找到可用 Python，无法安全写入 UTF-8 文件" >&2; exit 1; }

"$PYTHON" - "$TARGET/PRD.md" "$TARGET/STATUS.md" "$REQ_DIR/README.md" "$TITLE" "$ID" "$ITEM_TYPE" "$PARENT" "$PRIORITY" "$SPEC_STATUS" "$SPEC_REASON" "$USER_NAME" "$NOW" "$slug" <<'PY'
from pathlib import Path
import sys

prd_path, status_path, readme_path = map(Path, sys.argv[1:4])
title, req_id, item_type, parent, priority, spec_status, spec_reason, user_name, now, slug = sys.argv[4:]
replacements = {
    '<标题>': title, 'REQ-xxx': req_id, '<条目类型>': item_type, '<父需求>': parent,
    '<优先级>': priority, '<规格状态>': spec_status, '<规格原因码>': spec_reason,
    '<姓名>': user_name, '<时间>': now,
}
for file in (prd_path, status_path):
    text = file.read_text(encoding='utf-8')
    for old, new in replacements.items():
        text = text.replace(old, new)
    file.write_text(text, encoding='utf-8', newline='\n')

readme = readme_path.read_text(encoding='utf-8')
row = f'| [{req_id}](./{req_id}-{slug}/) | {title} | {item_type} | {parent} | {spec_status} | 待处理 | {priority} |  | {now} |\n'
anchor = '<!-- BOARD:END -->'
if anchor not in readme:
    raise SystemExit('README 缺 BOARD:END 锚点')
readme_path.write_text(readme.replace(anchor, row + anchor, 1), encoding='utf-8', newline='\n')
PY

printf '%03d\n' $((ID_NUM + 1)) > "$META/next-id.txt"
echo "已入池: $ID-$slug ($ITEM_TYPE/$SPEC_STATUS)"
echo "   PRD: $TARGET/PRD.md"
echo "   STATUS: $TARGET/STATUS.md"
echo "   下一个 ID: REQ-$(printf '%03d' $((ID_NUM + 1)))"
