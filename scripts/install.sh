#!/usr/bin/env bash
# dev-flow installer (bash) — Linux / macOS / Git Bash on Windows
# Usage:
#   bash <(curl -s https://gitee.com/oneHealer/claude-code-dev-flow/raw/main/scripts/install.sh)
#   ... --with-gates   额外注册执行保障层（编辑期 hooks + pre-push + verify-change）
# Or:
#   git clone <url> .claude/skills/dev-flow && bash .claude/skills/dev-flow/scripts/install.sh

set -euo pipefail

WITH_GATES="false"
for arg in "$@"; do
  case "$arg" in
    --with-gates) WITH_GATES="true" ;;
  esac
done

REPO="https://gitee.com/oneHealer/claude-code-dev-flow.git"
TARGET=".claude/skills/dev-flow"
CONFIG_DIR=".dev-flow"
CONFIG_FILE="$CONFIG_DIR/config.md"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=== Claude Code Dev-Flow Installer ===${NC}"
echo

command -v git >/dev/null 2>&1 || { echo -e "${RED}ERROR: git is required but was not found in PATH.${NC}"; exit 1; }

# 1. Verify project root (has .git or package.json or pom.xml etc.)
if [ ! -d ".git" ] && [ ! -f "package.json" ] && [ ! -f "pom.xml" ] && [ ! -f "build.gradle" ] && [ ! -f "go.mod" ] && [ ! -f "Cargo.toml" ]; then
  echo -e "${YELLOW}⚠️  Warning: not in a project root (no .git / package.json / pom.xml / etc.)${NC}"
  if [ ! -t 0 ]; then
    confirm="n"
    echo "Non-interactive mode detected. Use -y flag to auto-confirm."
    for arg in "$@"; do
      if [ "$arg" = "-y" ] || [ "$arg" = "--yes" ]; then
        confirm="y"
      fi
    done
  else
    read -p "Continue anyway? [y/N] " confirm
  fi
  [ "$confirm" != "y" ] && exit 1
fi

# 2. Install dev-flow
if [ -d "$TARGET" ]; then
  echo -e "${YELLOW}⚠️  $TARGET already exists.${NC}"
  if [ ! -t 0 ]; then
    confirm="y"
    echo "Non-interactive mode detected. Auto-updating."
    for arg in "$@"; do
      if [ "$arg" = "-n" ] || [ "$arg" = "--no" ]; then
        confirm="n"
      fi
    done
  else
    read -p "Update via git pull? [Y/n] " confirm
  fi
  if [ "$confirm" != "n" ]; then
    if (cd "$TARGET" && git pull origin main 2>/dev/null); then
      echo -e "${GREEN}✅ Updated dev-flow${NC}"
    else
      echo -e "${YELLOW}⚠️  git pull 失败（本地克隆/无 origin remote）：跳过更新，沿用现有版本${NC}"
    fi
  fi
else
  echo -e "${BLUE}→ Cloning dev-flow to $TARGET ...${NC}"
  mkdir -p "$(dirname "$TARGET")"
  git clone --depth 1 "$REPO" "$TARGET"
  VERSION=$(grep -m1 '"version"' "$TARGET/package.json" 2>/dev/null | sed -E 's/.*"version"[[:space:]]*:[[:space:]]*"([^"]+)".*/\1/' || true)
  [ -z "$VERSION" ] && VERSION="unknown"
  echo -e "${GREEN}✅ Cloned dev-flow v${VERSION}${NC}"
fi

# 3. Create .dev-flow/config.md from example
if [ -f "$CONFIG_FILE" ]; then
  echo -e "${YELLOW}⚠️  $CONFIG_FILE already exists. Skipping.${NC}"
else
  mkdir -p "$CONFIG_DIR"
  cp "$TARGET/.dev-flow.config.example.md" "$CONFIG_FILE"
  echo -e "${GREEN}✅ Created $CONFIG_FILE from template${NC}"
  echo -e "${YELLOW}   👉 Edit $CONFIG_FILE to fill your project values${NC}"
fi

# 4. Add to .gitignore (project decides whether to track .dev-flow/)
if [ -f ".gitignore" ] && ! grep -q "# dev-flow runtime state" .gitignore; then
  printf '\n# dev-flow runtime state (project-local; do not commit)\n.dev-flow/learnings.md\n.dev-flow/metrics.md\n.dev-flow/flow-state/\n' >> .gitignore
  echo -e "${GREEN}✅ Added dev-flow runtime files to .gitignore${NC}"
fi

# 5. Deploy pre-commit hook
HOOK_TARGET=".githooks"
if [ ! -d "$HOOK_TARGET" ]; then
    mkdir -p "$HOOK_TARGET"
fi
if [ -f "$HOOK_TARGET/pre-commit" ]; then
    echo -e "${YELLOW}⚠️  $HOOK_TARGET/pre-commit already exists. Checking for dev-flow checks.${NC}"
    if ! grep -q "DEVFLOW_HOOK" "$HOOK_TARGET/pre-commit" 2>/dev/null; then
        echo -e "${BLUE}→ Appending dev-flow gate to existing pre-commit hook...${NC}"
        echo "" >> "$HOOK_TARGET/pre-commit"
        echo "# =============================================================================" >> "$HOOK_TARGET/pre-commit"
        echo "# dev-flow status check (appended by dev-flow installer)" >> "$HOOK_TARGET/pre-commit"
        echo "# =============================================================================" >> "$HOOK_TARGET/pre-commit"
        cat >> "$HOOK_TARGET/pre-commit" << 'HOOK_EOF'
DEVFLOW_HOOK=".claude/skills/dev-flow/hooks/pre-commit"
if [ -f "$DEVFLOW_HOOK" ]; then
    sh "$DEVFLOW_HOOK" || exit $?
else
    echo "ERROR: dev-flow pre-commit hook missing: $DEVFLOW_HOOK"
    exit 1
fi
HOOK_EOF
        chmod +x "$HOOK_TARGET/pre-commit"
        echo -e "${GREEN}✅ Appended dev-flow commit gate to existing hook${NC}"
    fi
else
    cp "$TARGET/hooks/pre-commit" "$HOOK_TARGET/pre-commit"
    chmod +x "$HOOK_TARGET/pre-commit"
    echo -e "${GREEN}✅ Deployed pre-commit hook to $HOOK_TARGET/${NC}"
fi
# Set hooksPath (only if not already configured)
CURRENT_HOOKS=$(git config --get core.hooksPath 2>/dev/null || true)
if [ "$CURRENT_HOOKS" != "$HOOK_TARGET" ]; then
    git config core.hooksPath "$HOOK_TARGET"
    echo -e "${GREEN}✅ Set git core.hooksPath to $HOOK_TARGET${NC}"
fi

# 5b. (--with-gates) Deploy pre-push gate hook
if [ "$WITH_GATES" = "true" ]; then
  if [ -f "$HOOK_TARGET/pre-push" ]; then
    if ! grep -q "DEVFLOW_GATE_PREPUSH" "$HOOK_TARGET/pre-push" 2>/dev/null; then
        echo "" >> "$HOOK_TARGET/pre-push"
        echo "# DEVFLOW_GATE_PREPUSH (appended by dev-flow installer)" >> "$HOOK_TARGET/pre-push"
        cat >> "$HOOK_TARGET/pre-push" << 'PUSHEOF'
DEVFLOW_PREPUSH=".claude/skills/dev-flow/hooks/pre-push"
if [ -f "$DEVFLOW_PREPUSH" ]; then
    bash "$DEVFLOW_PREPUSH" || exit $?
fi
PUSHEOF
        chmod +x "$HOOK_TARGET/pre-push"
        echo -e "${GREEN}✅ Appended dev-flow pre-push gate to existing hook${NC}"
    fi
  else
    cp "$TARGET/hooks/pre-push" "$HOOK_TARGET/pre-push"
    chmod +x "$HOOK_TARGET/pre-push"
    echo -e "${GREEN}✅ Deployed pre-push gate hook to $HOOK_TARGET/${NC}"
  fi

  # 5c. (--with-gates) Register edit hooks into .claude/settings.json (idempotent merge via node)
  if command -v node >/dev/null 2>&1; then
    node "$TARGET/scripts/gates/register-hooks.cjs" "$PWD/.claude/settings.json" "$TARGET" && \
      echo -e "${GREEN}✅ Registered PreToolUse edit hooks in .claude/settings.json${NC}" || \
      echo -e "${YELLOW}⚠️  Edit hooks registration skipped (see message above)${NC}"
  else
    echo -e "${YELLOW}⚠️  node not found: edit hooks not registered (gates verify/push still usable)${NC}"
  fi
fi

# 6. Run doctor
echo
echo -e "${BLUE}→ Running doctor to validate config ...${NC}"
bash "$TARGET/scripts/doctor.sh" || true

# Update hook step reference in doctor output
echo ""

echo
echo -e "${GREEN}=== Installation complete ===${NC}"
echo
echo "Next steps:"
echo "  1. Edit $CONFIG_FILE — fill in your project's build/paths/db/etc."
echo "  2. In Claude Code: /dev-flow:quick (S 级) | :standard (M) | :full (L)"
echo "  3. See README.md for full docs"
echo
