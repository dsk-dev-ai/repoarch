#!/usr/bin/env bash
# Install the repoarch skill into common AI coding agents.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="$SCRIPT_DIR/skills/repoarch"

usage() {
  cat <<'EOF'
Install repoarch as an agent skill.

Usage:
  ./install.sh [cli|cursor|claude|codex|opencode|all] [--global]

Examples:
  ./install.sh all            # install everywhere
  ./install.sh cursor         # Cursor only
  ./install.sh claude --global# Claude Code (global) only
EOF
}

install_cli() {
  python3 -m pip install "$SCRIPT_DIR" || {
    echo "pip install failed. Install manually: pip install repoarch" >&2
    return 1
  }
  echo "✅ repoarch CLI installed (run 'repoarch --help')"
}

install_cursor() {
  local dest
  dest="${HOME}/.cursor/skills/repoarch"
  [ -d "${HOME}/.cursor/skills" ] || mkdir -p "${HOME}/.cursor/skills"
  cp -r "$SKILL_SRC" "$dest"
  echo "✅ repoarch skill -> $dest"
}

install_claude() {
  local dest
  dest="${HOME}/.claude/skills/repoarch"
  [ -d "${HOME}/.claude/skills" ] || mkdir -p "${HOME}/.claude/skills"
  cp -r "$SKILL_SRC" "$dest"
  echo "✅ repoarch skill -> $dest"
}

install_codex() {
  local dest
  dest="${HOME}/.codex/skills/repoarch"
  [ -d "${HOME}/.codex/skills" ] || mkdir -p "${HOME}/.codex/skills"
  cp -r "$SKILL_SRC" "$dest"
  echo "✅ repoarch skill -> $dest"
}

install_opencode() {
  local dest
  dest="${HOME}/.config/opencode/skills/repoarch"
  [ -d "${HOME}/.config/opencode/skills" ] || mkdir -p "${HOME}/.config/opencode/skills"
  cp -r "$SKILL_SRC" "$dest"
  echo "✅ repoarch skill -> $dest"
}

TARGET="${1:-all}"
case "$TARGET" in
  cli)       install_cli ;;
  cursor)    install_cursor ;;
  claude)    install_claude ;;
  codex)     install_codex ;;
  opencode)  install_opencode ;;
  all)
    install_cli
    install_cursor 2>/dev/null || true
    install_claude 2>/dev/null || true
    install_codex 2>/dev/null || true
    install_opencode 2>/dev/null || true
    ;;
  -h|--help|help) usage ;;
  *) echo "Unknown target: $TARGET"; usage; exit 1 ;;
esac
