#!/usr/bin/env bash
# bump-version.sh — Multi-file version sync for dev-flow
# Usage: bash scripts/bump-version.sh [major|minor|patch] [--dry-run] [--sync-superpowers <path>]
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
CONFIG="$ROOT_DIR/.version-bump.json"

# Parse arguments
BUMP_TYPE="${1:-patch}"
DRY_RUN=false
SYNC_SP_PATH=""

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=true ;;
    --sync-superpowers) shift; SYNC_SP_PATH="${1:-}" ;;
    major|minor|patch) BUMP_TYPE="$1" ;;
  esac
  shift
done

if [ ! -f "$CONFIG" ]; then
  echo "ERROR: .version-bump.json not found at $CONFIG"
  exit 1
fi

# Python 可用性前置检查
if ! command -v python3 >/dev/null 2>&1 && ! command -v python >/dev/null 2>&1; then
  echo "ERROR: python3 or python is required but not found." >&2
  exit 1
fi

# Get current version
CURRENT=$(python3 -c "import json; print(json.load(open('$CONFIG'))['currentVersion'])" || \
           python -c "import json; print(json.load(open('$CONFIG'))['currentVersion'])")

if [ -z "$CURRENT" ]; then
  echo "ERROR: Could not parse currentVersion from .version-bump.json"
  exit 1
fi

# Calculate new version
IFS='.' read -r MAJOR MINOR PATCH <<< "$CURRENT"
case "$BUMP_TYPE" in
  major) MAJOR=$((MAJOR + 1)); MINOR=0; PATCH=0 ;;
  minor) MINOR=$((MINOR + 1)); PATCH=0 ;;
  patch) PATCH=$((PATCH + 1)) ;;
  *) echo "Usage: $0 [major|minor|patch] [--dry-run]"; exit 1 ;;
esac
NEW_VERSION="$MAJOR.$MINOR.$PATCH"

echo "Bumping version: $CURRENT → $NEW_VERSION"
if [ "$DRY_RUN" = true ]; then
  echo "[DRY RUN] No files will be modified."
fi

# Get files list from config
FILES=$(python3 -c "
import json
cfg = json.load(open('$CONFIG'))
for f in cfg.get('files', []):
    print(f['path'])
" || python -c "
import json
cfg = json.load(open('$CONFIG'))
for f in cfg.get('files', []):
    print(f['path'])
")

if [ -z "$FILES" ]; then
  echo "WARNING: No files listed in .version-bump.json. Nothing to bump."
fi

while IFS= read -r rel_path; do
  [ -z "$rel_path" ] && continue
  file="$ROOT_DIR/$rel_path"
  if [ ! -f "$file" ]; then
    echo "  SKIP: $rel_path (not found)"
    continue
  fi

  # Check if this file has a custom linePattern
  LINE_PATTERN=$(python3 -c "
import json
cfg = json.load(open('$CONFIG'))
for f in cfg.get('files', []):
    if f['path'] == '$rel_path' and 'linePattern' in f:
        print(f['linePattern'])
        break
" || python -c "
import json
cfg = json.load(open('$CONFIG'))
for f in cfg.get('files', []):
    if f['path'] == '$rel_path' and 'linePattern' in f:
        print(f['linePattern'])
        break
")

  if [ "$DRY_RUN" = true ]; then
    echo "  WOULD UPDATE: $rel_path ($CURRENT → $NEW_VERSION)"
  else
    if [ -n "$LINE_PATTERN" ]; then
      # Use linePattern for YAML-style files (e.g., ^version: → version: "NEW")
      if [[ "$(uname)" == "Darwin" ]]; then
        sed -i '' "s/\\(${LINE_PATTERN}\\) \"${CURRENT}\"/\\1 \"${NEW_VERSION}\"/g" "$file"
      else
        sed -i "s/\\(${LINE_PATTERN}\\) \"${CURRENT}\"/\\1 \"${NEW_VERSION}\"/g" "$file"
      fi
    else
      # Default JSON pattern
      if [[ "$(uname)" == "Darwin" ]]; then
        sed -i '' "s/\"version\": \"$CURRENT\"/\"version\": \"$NEW_VERSION\"/g" "$file"
        sed -i '' "s/\"currentVersion\": \"$CURRENT\"/\"currentVersion\": \"$NEW_VERSION\"/g" "$file"
      else
        sed -i "s/\"version\": \"$CURRENT\"/\"version\": \"$NEW_VERSION\"/g" "$file"
        sed -i "s/\"currentVersion\": \"$CURRENT\"/\"currentVersion\": \"$NEW_VERSION\"/g" "$file"
      fi
    fi
    echo "  UPDATED: $rel_path"
  fi
done <<< "$FILES"

# Update .version-bump.json itself
if [ "$DRY_RUN" = false ]; then
  if [[ "$(uname)" == "Darwin" ]]; then
    sed -i '' "s/\"currentVersion\": \"$CURRENT\"/\"currentVersion\": \"$NEW_VERSION\"/g" "$CONFIG"
  else
    sed -i "s/\"currentVersion\": \"$CURRENT\"/\"currentVersion\": \"$NEW_VERSION\"/g" "$CONFIG"
  fi
  echo "  UPDATED: .version-bump.json"
fi

echo ""
echo "Version bump complete: $CURRENT → $NEW_VERSION"

# Sync superpowers (future use)
if [ -n "$SYNC_SP_PATH" ]; then
  echo ""
  echo "Superpowers sync from: $SYNC_SP_PATH"
  echo "NOTE: Manual review required. Compare merged content diffs and update sub-skills as needed."
fi
