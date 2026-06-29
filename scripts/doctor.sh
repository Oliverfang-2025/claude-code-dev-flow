#!/usr/bin/env bash
# dev-flow doctor — validate .dev-flow/config.md
# Usage: bash .claude/skills/dev-flow/scripts/doctor.sh
# Cross-platform (Linux / macOS / Git Bash on Windows)

CONFIG=".dev-flow/config.md"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PLUGIN_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

PASS=0
FAIL=0
WARN=0

ok()    { echo -e "${GREEN}OK${NC}  $1"; PASS=$((PASS+1)); }
fail()  { echo -e "${RED}FAIL${NC} $1"; FAIL=$((FAIL+1)); }
warn()  { echo -e "${YELLOW}WARN${NC} $1"; WARN=$((WARN+1)); }

echo "=== dev-flow doctor ==="
echo

# 外部命令检查
for cmd in grep awk head sed wc; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "❌ Required command '$cmd' not found" >&2
    exit 1
  fi
done

# 1. config.md exists
if [ ! -f "$CONFIG" ]; then
  fail "$CONFIG not found. Run install.sh first."
  echo; echo "Summary: $PASS passed, $FAIL failed, $WARN warnings"
  exit 1
fi
ok "$CONFIG exists"

# 2. Has frontmatter
if ! head -1 "$CONFIG" | grep -q '^---$'; then
  fail "$CONFIG missing YAML frontmatter (must start with ---)"
fi

# 3. Extract frontmatter (between first two --- lines)
FRONTMATTER=$(awk '/^---$/{count++; next} count==1' "$CONFIG")

# Helper: check if a key under a section has a non-empty value
# Uses awk for portability (no rev/cut needed)
check_key() {
  local section=$1
  local key=$2
  local label="${section}.${key}"

  # Find lines in section, then check if key has value
  local found=$(echo "$FRONTMATTER" | awk -v sec="$section" -v key="$key" '
    BEGIN { in_section=0 }
    # Top-level section start (no leading space + section: at start)
    /^[a-z_]+:/ {
      if ($0 ~ "^"sec":") { in_section=1; next }
      else { in_section=0; next }
    }
    in_section && /^[[:space:]]+/ {
      # Match indented key with value
      if ($0 ~ "^[[:space:]]+"key":[[:space:]]+\\S") { print "yes"; exit }
    }
  ')

  if [ "$found" = "yes" ]; then
    ok "$label configured"
    return 0
  else
    return 1
  fi
}

required() {
  if ! check_key "$1" "$2"; then
    fail "${1}.${2} missing or empty"
  fi
}

optional() {
  if ! check_key "$1" "$2"; then
    warn "${1}.${2} empty (some features may degrade)"
  fi
}

# 4. Required fields
required "project" "name"
required "project" "default_branch"
required "stack"   "language"
required "build"   "backend_full"
required "paths"   "plan_dir"

# 5. Optional but recommended
optional "stack"   "frontend"
optional "stack"   "database"
optional "build"   "frontend_install"
optional "paths"   "worktree_root"

# 5a. Industry-adapter optional dimensions (semicon/manufacturing). All optional — generic projects may omit.
if echo "$FRONTMATTER" | grep -qE "^storage:"; then
  ok "storage section present (multi-store for industry adapters)"
fi
if echo "$FRONTMATTER" | grep -qE "^sites:"; then
  ok "sites section present (multi-site isolation)"
fi
if echo "$FRONTMATTER" | grep -qE "^complexity_factors:"; then
  ok "complexity_factors present (multi-dimension routing)"
else
  # not warned — pure file-count routing is the default and valid for generic projects
  :
fi

# 5b. Detect OSAT project residue (real project strings that must not appear in a generic config).
# `my-project*` / `app.jar` / `com.example.project` are legitimate neutral placeholders — NOT flagged.
if echo "$FRONTMATTER" | grep -qE "ktg-mes|ktg-mes-ui|osat-x|yxjs-cim|com\.ktg|com\.yxjs"; then
  fail "config contains OSAT project residue (ktg-mes/osat-x/yxjs-cim/com.ktg/com.yxjs); replace with your project's real values in .dev-flow/config.md"
fi

# 5c. Detect unchanged template values that pass presence checks but will fail for real projects.
if echo "$FRONTMATTER" | grep -qE "my-project|example-project|your-project|src/main/java/com/example|项目一句话描述"; then
  warn "config still contains template/generic example values; edit .dev-flow/config.md for your project"
fi

# 6. Top-level sections (test_accounts / patterns_enabled are list keys, not nested)
if echo "$FRONTMATTER" | grep -qE "^test_accounts:"; then
  ok "test_accounts configured"
else
  warn "test_accounts empty (E2E multi-role validation degraded)"
fi

if echo "$FRONTMATTER" | grep -qE "^patterns_enabled:"; then
  ok "patterns_enabled configured"
else
  warn "patterns_enabled empty (no stack-specific patterns activated)"
fi

# 7. Check for unresolved {{config.*}} placeholders in dev-flow files
SKILL_DIR=""
for candidate in ".claude/skills/dev-flow" ".codex/skills/dev-flow" "skills/dev-flow" "$PLUGIN_ROOT/skills/dev-flow"; do
  if [ -d "$candidate" ]; then
    SKILL_DIR="$candidate"
    break
  fi
done

if [ -n "$SKILL_DIR" ]; then
  UNRESOLVED=$(grep -r '{{config\.' "$SKILL_DIR" --include='*.md' \
    --exclude-dir=node_modules \
    --exclude='.dev-flow.config.example.md' \
    --exclude='REFACTOR_NOTES.md' \
    --exclude='_common.md' \
    -l 2>/dev/null | wc -l)
  if [ "$UNRESOLVED" -gt 0 ]; then
    ok "Placeholders detected in $UNRESOLVED files (will be replaced at runtime)"
  fi
fi

# 8. project_rules existence + referenced files (with framework fallback)
SKILL_BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
GOVERNANCE_DIR="$SKILL_BASE/references/governance"
if echo "$FRONTMATTER" | grep -qE "^project_rules:"; then
  ok "project_rules section present"
  RULE_PATHS=$(echo "$FRONTMATTER" | grep -oE '\.claude/rules/[A-Za-z0-9_./-]+\.md' | sort -u)
  if [ -n "$RULE_PATHS" ]; then
    while IFS= read -r path; do
      rule_name=$(basename "$path")
      if [ -f "$path" ]; then
        ok "  found: $path"
      elif [ -f "$GOVERNANCE_DIR/$rule_name" ]; then
        warn "  $path missing in project, using framework fallback: references/governance/$rule_name (customize .claude/rules/ to override)"
      else
        warn "  missing: $path (no project file, no framework fallback in references/governance/$rule_name)"
      fi
    done <<< "$RULE_PATHS"
  fi
else
  warn "project_rules section absent (phase Required Reading will use framework fallback in references/governance/)"
fi

# 9. Python check (required by pre-commit hook encoding checks)
if command -v python3 >/dev/null 2>&1; then
  ok "python3 found (pre-commit encoding checks available)"
elif command -v python >/dev/null 2>&1; then
  ok "python found (pre-commit encoding checks available)"
else
  warn "python not found (pre-commit encoding checks will be skipped)"
fi

# 10. SKILL.md exists (check installed, project-local, and dev-repo paths)
SKILL_FILE_PRESENT=0
for candidate in \
  ".claude/skills/dev-flow/SKILL.md" \
  ".codex/skills/dev-flow/SKILL.md" \
  "skills/dev-flow/SKILL.md" \
  "$PLUGIN_ROOT/skills/dev-flow/SKILL.md"; do
  if [ -f "$candidate" ]; then
    SKILL_FILE_PRESENT=1
    break
  fi
done

if [ "$SKILL_FILE_PRESENT" -eq 1 ]; then
  ok "SKILL.md present"
else
  fail "SKILL.md missing — dev-flow not properly installed"
fi

# 10. Summary
echo
echo "=== Summary ==="
echo -e "${GREEN}Passed:${NC}   $PASS"
[ $WARN -gt 0 ] && echo -e "${YELLOW}Warnings:${NC} $WARN"
[ $FAIL -gt 0 ] && echo -e "${RED}Failed:${NC}   $FAIL"

if [ $FAIL -gt 0 ]; then
  echo; echo -e "${RED}Doctor failed. Fix errors above.${NC}"
  exit 1
fi
if [ $WARN -gt 0 ]; then
  echo; echo -e "${YELLOW}Doctor passed with warnings.${NC}"
  exit 0
fi
echo; echo -e "${GREEN}All checks passed!${NC}"
exit 0
