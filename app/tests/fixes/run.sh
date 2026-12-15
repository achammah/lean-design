#!/bin/sh
# Runs the fix checks; exit 0 only when all pass. Usage: PW=<playwright-core index.js> sh tests/fixes/run.sh
OUT="${OUT:-${TMPDIR:-/tmp}/design-rules-fixes}"; mkdir -p "$OUT"
cd "$(dirname "$0")" || exit 1
fails=0
for t in f1-two-tabs f2-retired-rule f3-draft f4-undo f5-edit-empty f6-misc f7-visual f8-storage-full-keeps f9-round2 f10-toast; do
  [ -f "$t.mjs" ] || continue
  node "$t.mjs" > "$OUT/$t.log" 2>&1; rc=$?
  echo "$t exit $rc | $(tail -1 "$OUT/$t.log")"
  [ $rc -ne 0 ] && fails=$((fails+1))
done
echo "FIXES: $fails failed"
exit $fails
