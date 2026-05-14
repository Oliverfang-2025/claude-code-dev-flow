#!/usr/bin/env bash
#
# sync-to-codex-plugin.sh
#
# Package dev-flow as a Codex plugin:
# 1. Flatten codex/ entry files to plugin root
# 2. Copy shared content (phases, verifiers, etc.)
# 3. Exclude Claude Code-specific files (commands/, CLAUDE.md, etc.)
# 4. Output to a temp directory (or specified output dir)
#
# Usage:
#   ./scripts/sync-to-codex-plugin.sh              # package to temp dir
#   ./scripts/sync-to-codex-plugin.sh -n           # dry run
#   ./scripts/sync-to-codex-plugin.sh -o ./dist    # output to specific dir
#
# Requires: bash, git
# Optional: rsync (falls back to cp on Windows)

set -euo pipefail

# =============================================================================
# Config
# =============================================================================

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SOURCE="$(cd "$SCRIPT_DIR/.." && pwd)"
OUTPUT=""

DRY_RUN=0

usage() {
  sed -n '/^# Usage:/,/^# Requires:/s/^# \{0,1\}//p' "$0"
  exit "${1:-0}"
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -n|--dry-run) DRY_RUN=1; shift ;;
    -o|--output)  OUTPUT="$2"; shift 2 ;;
    -h|--help)    usage 0 ;;
    *)            echo "Unknown arg: $1" >&2; usage 2 ;;
  esac
done

# =============================================================================
# Preflight
# =============================================================================

die() { echo "ERROR: $*" >&2; exit 1; }

command -v git >/dev/null || die "git not found in PATH"

HAS_RSYNC=false
if command -v rsync >/dev/null 2>&1; then
  HAS_RSYNC=true
fi

[[ -f "$SOURCE/codex/SKILL.md" ]] || die "codex/SKILL.md not found"
[[ -f "$SOURCE/codex/.codex-plugin/plugin.json" ]] || die "codex/.codex-plugin/plugin.json not found"

# =============================================================================
# Prepare output directory
# =============================================================================

CLEANUP_DIR=""
cleanup() {
  if [[ -n "$CLEANUP_DIR" ]]; then
    rm -rf "$CLEANUP_DIR"
  fi
}
trap cleanup EXIT

if [[ -n "$OUTPUT" ]]; then
  DEST="$(cd "$OUTPUT" 2>/dev/null && pwd)" || die "Output directory does not exist: $OUTPUT"
else
  CLEANUP_DIR="$(mktemp -d)"
  DEST="$CLEANUP_DIR/dev-flow"
fi

mkdir -p "$DEST"

# =============================================================================
# Exclude list
# =============================================================================

EXCLUDES=(
  "/.claude/"
  "/.codex/"
  "/.git/"
  "/.gitattributes"
  "/.github/"
  "/.gitignore"
  ".DS_Store"

  "/commands/"
  "/codex/"
  "/docs/"
  "/scripts/sync-to-codex-plugin.sh"
  "/REFACTOR_NOTES.md"
  "/CLAUDE.md"
)

RSYNC_ARGS=(-av --delete --delete-excluded)
for pat in "${EXCLUDES[@]}"; do
  RSYNC_ARGS+=(--exclude="$pat")
done

# =============================================================================
# Step 1: Copy shared content
# =============================================================================

echo "=== Syncing shared content ==="

if $HAS_RSYNC; then
  RSYNC_ARGS=(-av --delete --delete-excluded)
  for pat in "${EXCLUDES[@]}"; do
    RSYNC_ARGS+=(--exclude="$pat")
  done
  rsync "${RSYNC_ARGS[@]}" "$SOURCE/" "$DEST/"
else
  # Fallback for Windows (no rsync): manual copy with excludes
  for dir in phases verifiers patterns helpers prompts references state scripts; do
    if [[ -d "$SOURCE/$dir" ]]; then
      mkdir -p "$DEST/$dir"
      cp -r "$SOURCE/$dir/"* "$DEST/$dir/" 2>/dev/null || true
    fi
  done
  # Copy root files
  for f in .dev-flow.config.example.md package.json .version-bump.json; do
    [[ -f "$SOURCE/$f" ]] && cp "$SOURCE/$f" "$DEST/$f"
  done
  # Remove excluded items that may have been copied
  for exc in commands codex docs .claude .codex .git CLAUDE.md REFACTOR_NOTES.md; do
    rm -rf "$DEST/$exc" 2>/dev/null || true
  done
  rm -f "$DEST/scripts/sync-to-codex-plugin.sh" 2>/dev/null || true
fi

# =============================================================================
# Step 2: Flatten codex/ entry files to plugin root
# =============================================================================

echo "=== Flattening codex/ entry files ==="

cp "$SOURCE/codex/SKILL.md" "$DEST/SKILL.md"

mkdir -p "$DEST/.codex-plugin"
cp "$SOURCE/codex/.codex-plugin/plugin.json" "$DEST/.codex-plugin/plugin.json"

mkdir -p "$DEST/references"
cp "$SOURCE/codex/references/platform-tools.md" "$DEST/references/platform-tools.md"

# =============================================================================
# Step 3: Verify packaged structure
# =============================================================================

echo ""
echo "=== Package structure ==="
find "$DEST" -maxdepth 2 -type f | sed "s|$DEST/||" | sort

echo ""
echo "=== Key file checks ==="
for f in SKILL.md .codex-plugin/plugin.json references/platform-tools.md phases/_common.md phases/01-design.md; do
  if [[ -f "$DEST/$f" ]]; then
    echo "  ✅ $f"
  else
    echo "  ❌ $f MISSING"
  fi
done

echo ""
echo "=== Excluded files (should NOT exist) ==="
for f in commands/ CLAUDE.md codex/ docs/; do
  if [[ -e "$DEST/$f" ]]; then
    echo "  ❌ $f EXISTS (should be excluded)"
  else
    echo "  ✅ $f excluded"
  fi
done

# =============================================================================
# Done
# =============================================================================

echo ""
if [[ $DRY_RUN -eq 1 ]]; then
  echo "Dry run complete. Output at: $DEST"
  echo "Remove with: rm -rf $DEST"
else
  echo "Package complete: $DEST"
  if [[ -n "$CLEANUP_DIR" ]]; then
    echo "(temp directory, will be cleaned on exit)"
    echo "To preserve, re-run with: -o /path/to/output"
  fi
fi
