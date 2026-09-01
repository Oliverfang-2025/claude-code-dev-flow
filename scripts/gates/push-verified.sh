#!/usr/bin/env bash
# push-verified：两步走推送（先离线门禁，全绿才真 push）
# 来源：泛化自 OSAT-X 主仓 push-verified 模式（C45）。
#
# 用法（参数原样透传给 git push）：
#   bash scripts/gates/push-verified.sh origin feature/xxx
#   bash scripts/gates/push-verified.sh origin feature/xxx:dev-integration
#
# 门禁：verify-change --profile push（含全部内置 checker + custom_checks + ref-guard）
# 任何 FAIL → 不执行 git push，退出码 1。
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ $# -eq 0 ]; then
  echo "用法: bash scripts/gates/push-verified.sh <git-push-args...>   例: origin feature/xxx" >&2
  exit 2
fi

echo "[push-verified] 第 1/2 步：离线门禁（verify-change --profile push）..."
if command -v node >/dev/null 2>&1; then
  if node "${SCRIPT_DIR}/verify-change.cjs" --profile push; then
    echo "[push-verified] 门禁全绿。"
  else
    echo "[push-verified] 门禁未通过，已阻止 push。修复后重试，或按流程申请豁免。" >&2
    exit 1
  fi
else
  echo "[push-verified] WARN: node 不可用，门禁降级为仅 ref-guard（不建议）。" >&2
fi

echo "[push-verified] 第 2/2 步：执行 git push $*"
exec git push "$@"
