#!/usr/bin/env bash
# dev-flow installer (bash) — Linux / macOS / Git Bash on Windows
# Usage:
#   bash <(curl -s https://gitee.com/oneHealer/claude-code-dev-flow/raw/main/scripts/install.sh)
# Or:
#   git clone <url> .claude/skills/dev-flow && bash .claude/skills/dev-flow/scripts/install.sh

set -e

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
  read -p "Continue anyway? [y/N] " confirm
  [ "$confirm" != "y" ] && exit 1
fi

# 2. Install dev-flow
if [ -d "$TARGET" ]; then
  echo -e "${YELLOW}⚠️  $TARGET already exists.${NC}"
  read -p "Update via git pull? [Y/n] " confirm
  if [ "$confirm" != "n" ]; then
    cd "$TARGET" && git pull origin main && cd - > /dev/null
    echo -e "${GREEN}✅ Updated dev-flow${NC}"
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
if [ -f ".gitignore" ] && ! grep -q "^.dev-flow/learnings.md" .gitignore; then
  echo "" >> .gitignore
  echo "# dev-flow runtime state (project-local; do not commit)" >> .gitignore
  echo ".dev-flow/learnings.md" >> .gitignore
  echo ".dev-flow/metrics.md" >> .gitignore
  echo ".dev-flow/flow-state/" >> .gitignore
  echo -e "${GREEN}✅ Added dev-flow runtime files to .gitignore${NC}"
fi

# 5. Run doctor
echo
echo -e "${BLUE}→ Running doctor to validate config ...${NC}"
bash "$TARGET/scripts/doctor.sh" || true

echo
echo -e "${GREEN}=== Installation complete ===${NC}"
echo
echo "Next steps:"
echo "  1. Edit $CONFIG_FILE — fill in your project's build/paths/db/etc."
echo "  2. In Claude Code: /dev-flow:quick (S 级) | :standard (M) | :full (L)"
echo "  3. See README.md for full docs"
echo
