#!/usr/bin/env bash
# Lean Design Studio: one command. Makes .venv, installs, starts on port 8620 (the next free one if taken).
set -euo pipefail
cd "$(dirname "$0")"
# local.env (not tracked): settings of this machine, as NAME=value lines (for example LEAN_KEYS_DIR, LEAN_SCRUB_NAMES). Read when it exists.
if [ -f local.env ]; then set -a; . ./local.env; set +a; fi

PY="${PYTHON:-}"
if [ -z "$PY" ]; then
  for c in python3.12 python3.13 python3; do command -v "$c" >/dev/null 2>&1 && PY="$c" && break; done
fi
[ -n "$PY" ] || { echo "Python 3.12 is needed and was not found. Install it (for example: brew install python@3.12)." >&2; exit 1; }
"$PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)' \
  || { echo "Python 3.12 or newer is needed; $PY is $("$PY" -V 2>&1). Set PYTHON=/path/to/python3.12." >&2; exit 1; }

if [ ! -x .venv/bin/python ]; then
  echo "Making .venv ..."
  "$PY" -m venv .venv
fi
REQS=(server/requirements.txt)
[ -f requirements.txt ] && REQS+=(requirements.txt)
STAMP=".venv/.installed"
NOW="$(cat "${REQS[@]}" | shasum | cut -d' ' -f1)"
if [ ! -f "$STAMP" ] || [ "$(cat "$STAMP")" != "$NOW" ]; then
  echo "Installing packages ..."
  ARGS=(); for r in "${REQS[@]}"; do ARGS+=(-r "$r"); done
  .venv/bin/python -m pip install --quiet --disable-pip-version-check "${ARGS[@]}"
  echo "$NOW" > "$STAMP"
fi

[ -f models/frames.onnx ] || echo "Note: models/frames.onnx is missing. The frame finder is off until it is there (see README)."
KEYS_DIR="${LEAN_KEYS_DIR:-$HOME/.lean-design}"   # the one folder of the key files (gemini.key, stripe-test.key)
if [ -z "${GEMINI_API_KEY:-}" ] && [ ! -f "$KEYS_DIR/gemini.key" ]; then
  echo "Note: no Gemini key. Set GEMINI_API_KEY to turn the naming and judging on."
fi
exec .venv/bin/python -m server
