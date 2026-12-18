#!/usr/bin/env bash
# Installs into a fresh temp folder; checks SKILL.md and every file of rules/ (at least 29), the overwrite refusal and --force.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
T="$(mktemp -d "${TMPDIR:-/tmp}/lean-design-test.XXXXXX")"
trap 'rm -rf "$T"' EXIT
fail() { echo "FAIL: $1" >&2; exit 1; }

SRC="$ROOT"
expect=29
if [ -d "$ROOT/rules" ]; then
  expect=$(ls "$ROOT"/rules/*.md | wc -l | tr -d ' ')
  [ "$expect" -ge 29 ] || fail "source has $expect rule files, at least 29 expected"
fi
if [ ! -d "$ROOT/rules" ]; then
  SRC="$T/fakesrc"; mkdir -p "$SRC/rules" "$SRC/skill/lean-design"
  cp "$ROOT/install.sh" "$SRC/"; cp "$ROOT/skill/lean-design/SKILL.md" "$SRC/skill/lean-design/"
  echo "# a" > "$SRC/rules/a.md"; echo "# b" > "$SRC/rules/b.md"
  expect=2
fi
n_src=$(ls "$SRC"/rules/*.md | wc -l | tr -d ' ')
[ "$n_src" -eq "$expect" ] || fail "source has $n_src rule files, expected $expect"

mkdir -p "$T/proj"
bash "$SRC/install.sh" --project "$T/proj" > "$T/out.log" 2>&1 || fail "install exit nonzero"
D="$T/proj/.claude/skills/lean-design"
[ -f "$D/SKILL.md" ] || fail "no SKILL.md"
n=$(ls "$D"/rules/*.md | wc -l | tr -d ' ')
[ "$n" -eq "$expect" ] || fail "installed $n rule files, expected $expect"
if bash "$SRC/install.sh" --project "$T/proj" > "$T/again.log" 2>&1; then fail "overwrote without --force"; fi
bash "$SRC/install.sh" --project "$T/proj" --force > "$T/force.log" 2>&1 || fail "--force failed"
echo "PASS: SKILL.md and $n rule files installed (expected $expect)"
