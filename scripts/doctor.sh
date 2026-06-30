#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [ -n "${DEVFLOW_PYTHON:-}" ] && "$DEVFLOW_PYTHON" --version >/dev/null 2>&1; then
  PYTHON_BIN="$DEVFLOW_PYTHON"
elif command -v python3 >/dev/null 2>&1 && python3 --version >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1 && python --version >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "ERROR: Python 3 is required to run dev-flow doctor." >&2
  exit 1
fi

exec "$PYTHON_BIN" "$SCRIPT_DIR/dev_flow_doctor.py" "$@"
