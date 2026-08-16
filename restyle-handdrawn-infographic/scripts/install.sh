#!/usr/bin/env bash
set -euo pipefail

usage() {
  echo "Usage: $0 [--both|--codex|--claude]"
  echo "Optional overrides: CODEX_SKILLS_DIR, CLAUDE_SKILLS_DIR"
}

mode="both"
if [[ $# -gt 1 ]]; then
  usage
  exit 2
fi
if [[ $# -eq 1 ]]; then
  case "$1" in
    --both) mode="both" ;;
    --codex) mode="codex" ;;
    --claude) mode="claude" ;;
    -h|--help) usage; exit 0 ;;
    *) usage; exit 2 ;;
  esac
fi

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
skill_dir="$(cd "${script_dir}/.." && pwd)"
codex_dir="${CODEX_SKILLS_DIR:-${HOME}/.agents/skills}"
claude_dir="${CLAUDE_SKILLS_DIR:-${HOME}/.claude/skills}"

install_link() {
  local parent="$1"
  local target="${parent}/restyle-handdrawn-infographic"
  mkdir -p "$parent"

  if [[ -L "$target" ]]; then
    local resolved
    resolved="$(cd "$(dirname "$target")" && realpath "$(readlink "$target")" 2>/dev/null || true)"
    if [[ "$resolved" == "$skill_dir" ]]; then
      echo "reused $target"
      return
    fi
  fi

  if [[ -e "$target" || -L "$target" ]]; then
    echo "error: $target already exists; refusing to overwrite it" >&2
    exit 1
  fi

  ln -s "$skill_dir" "$target"
  echo "installed $target -> $skill_dir"
}

if [[ "$mode" == "both" || "$mode" == "codex" ]]; then
  install_link "$codex_dir"
fi
if [[ "$mode" == "both" || "$mode" == "claude" ]]; then
  install_link "$claude_dir"
fi
