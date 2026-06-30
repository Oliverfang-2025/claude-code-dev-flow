#!/usr/bin/env bash
# bump-version.sh — Multi-file version sync for dev-flow
# Usage: bash scripts/bump-version.sh [major|minor|patch] [--dry-run] [--sync-current] [--validate-only] [--sync-superpowers <path>]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
CONFIG="$ROOT_DIR/.version-bump.json"

# Parse arguments
BUMP_TYPE="patch"
DRY_RUN=false
SYNC_CURRENT=false
VALIDATE_ONLY=false
SYNC_SP_PATH=""
usage() {
  echo "Usage: bump-version.sh [major|minor|patch] [--dry-run] [--sync-current] [--validate-only] [--sync-superpowers <path>]" >&2
}

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=true ;;
    --sync-current) SYNC_CURRENT=true ;;
    --validate-only) VALIDATE_ONLY=true ;;
    --sync-superpowers)
      shift
      if [ $# -eq 0 ] || [ -z "${1:-}" ]; then
        echo "ERROR: --sync-superpowers requires a path" >&2
        usage
        exit 1
      fi
      SYNC_SP_PATH="$1"
      ;;
    major|minor|patch) BUMP_TYPE="$1" ;;
    *)
      echo "ERROR: Unknown argument: $1" >&2
      usage
      exit 1
      ;;
  esac
  shift
done

if [ ! -f "$CONFIG" ]; then
  echo "ERROR: .version-bump.json not found at $CONFIG"
  exit 1
fi

PYTHON_BIN=""
for candidate in python3 python; do
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c "import json, re, sys" >/dev/null 2>&1; then
    PYTHON_BIN="$candidate"
    break
  fi
done

if [ -z "$PYTHON_BIN" ]; then
  echo "ERROR: python3 or python is required but not found." >&2
  exit 1
fi

export ROOT_DIR CONFIG BUMP_TYPE DRY_RUN SYNC_CURRENT VALIDATE_ONLY
"$PYTHON_BIN" <<'PY'
import json
import os
import re
import sys
from pathlib import Path

root = Path(os.environ["ROOT_DIR"])
config_path = Path(os.environ["CONFIG"])
bump_type = os.environ["BUMP_TYPE"]
dry_run = os.environ["DRY_RUN"] == "true"
sync_current = os.environ["SYNC_CURRENT"] == "true"
validate_only = os.environ["VALIDATE_ONLY"] == "true"


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def load_config() -> dict:
    try:
        return json.loads(config_path.read_text(encoding="utf-8-sig"))
    except Exception as exc:
        fail(f"could not parse .version-bump.json: {exc}")


def calculate_version(current: str) -> str:
    try:
        major, minor, patch = [int(part) for part in current.split(".")]
    except ValueError:
        fail(f"invalid currentVersion: {current}")
    if bump_type == "major":
        return f"{major + 1}.0.0"
    if bump_type == "minor":
        return f"{major}.{minor + 1}.0"
    if bump_type == "patch":
        return f"{major}.{minor}.{patch + 1}"
    fail("Usage: bump-version.sh [major|minor|patch] [--dry-run] [--sync-current]")
    raise AssertionError("unreachable")


def read_version(entry: dict) -> str:
    path = root / entry["path"]
    if not path.exists():
        fail(f"{entry['path']} listed in .version-bump.json but file is missing")
    text = path.read_text(encoding="utf-8-sig")
    if "linePattern" in entry:
        match = re.search(rf"(?m){entry['linePattern']}\s+\"?([^\"\s]+)\"?", text)
        if not match:
            fail(f"{entry['path']} has no version line matching {entry['linePattern']!r}")
        return match.group(1)
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        fail(f"{entry['path']} is not valid JSON: {exc}")
    field = entry.get("field", "version")
    if field not in data:
        fail(f"{entry['path']} missing JSON field {field!r}")
    return str(data[field])


def write_version(entry: dict, old: str, new: str) -> None:
    path = root / entry["path"]
    text = path.read_text(encoding="utf-8-sig")
    if "linePattern" in entry:
        pattern = re.compile(rf"(?m)({entry['linePattern']})\s+\"?{re.escape(old)}\"?")
        updated, count = pattern.subn(rf'\1 "{new}"', text, count=1)
    else:
        field = re.escape(entry.get("field", "version"))
        pattern = re.compile(rf'("{field}"\s*:\s*)"{re.escape(old)}"')
        updated, count = pattern.subn(rf'\1"{new}"', text, count=1)
    if count != 1:
        fail(f"{entry['path']} did not contain expected version {old}; aborting")
    path.write_text(updated, encoding="utf-8", newline="\n")


def validate_versions(cfg: dict, expected: str) -> None:
    failures = []
    for entry in cfg.get("files", []):
        actual = read_version(entry)
        if actual != expected:
            failures.append(f"{entry['path']}: expected {expected}, found {actual}")
    if failures:
        print("Version validation failed:", file=sys.stderr)
        for item in failures:
            print(f"  {item}", file=sys.stderr)
        raise SystemExit(1)


cfg = load_config()
current = str(cfg.get("currentVersion", ""))
if not current:
    fail("currentVersion missing in .version-bump.json")

if not cfg.get("files"):
    fail("no files listed in .version-bump.json")

if validate_only:
    validate_versions(cfg, current)
    print(f"Version validation passed: {current}")
    raise SystemExit(0)

if sync_current:
    target = current
    print(f"Syncing version entries to currentVersion: {target}")
else:
    validate_versions(cfg, current)
    target = calculate_version(current)
    print(f"Bumping version: {current} -> {target}")

if dry_run:
    print("[DRY RUN] No files will be modified.")
    for entry in cfg["files"]:
        print(f"  WOULD UPDATE: {entry['path']} ({current} -> {target})")
    raise SystemExit(0)

for entry in cfg["files"]:
    actual = read_version(entry)
    if actual == target:
        print(f"  OK: {entry['path']} ({target})")
        continue
    expected_old = actual if sync_current else current
    write_version(entry, expected_old, target)
    print(f"  UPDATED: {entry['path']} ({actual} -> {target})")

if not sync_current:
    cfg["currentVersion"] = target
    config_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("  UPDATED: .version-bump.json")

cfg_after = load_config()
validate_versions(cfg_after, target)
if str(cfg_after.get("currentVersion")) != target:
    fail(f".version-bump.json currentVersion did not update to {target}")

print("")
print(f"Version sync complete: {current} -> {target}")
PY

# Sync superpowers (future use)
if [ -n "$SYNC_SP_PATH" ]; then
  echo ""
  echo "Superpowers sync from: $SYNC_SP_PATH"
  echo "NOTE: Manual review required. Compare merged content diffs and update sub-skills as needed."
fi
