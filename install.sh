#!/usr/bin/env bash
# Install the Lean Design skill (SKILL.md and rules/) into a project or into your home.
# Usage: install.sh [--project [DIR] | --home] [--force]
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mode="project"
target_root=""
force=0

while [ $# -gt 0 ]; do
  case "$1" in
    --home) mode="home" ;;
    --project) mode="project"
      if [ $# -gt 1 ] && [ "${2#--}" = "$2" ]; then target_root="$2"; shift; fi ;;
    --force) force=1 ;;
    -h|--help) sed -n '2,3p' "$0"; exit 0 ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done

if [ "$mode" = "home" ]; then
  dest="${HOME}/.claude/skills/lean-design"
else
  dest="${target_root:-$PWD}/.claude/skills/lean-design"
fi

src_skill="$HERE/skill/lean-design/SKILL.md"
src_rules="$HERE/rules"
[ -f "$src_skill" ] || { echo "missing $src_skill" >&2; exit 1; }
[ -d "$src_rules" ] || { echo "missing $src_rules" >&2; exit 1; }

if [ -e "$dest" ] && [ "$force" -ne 1 ]; then
  echo "refusing to overwrite $dest (use --force)" >&2
  exit 1
fi

mkdir -p "$dest/rules"
cp "$src_skill" "$dest/SKILL.md"
cp "$src_rules"/*.md "$dest/rules/"

echo "wrote $dest/SKILL.md"
n=0
for f in "$dest"/rules/*.md; do echo "wrote $f"; n=$((n+1)); done
echo "installed Lean Design: 1 skill file, $n rule files, into $dest"
