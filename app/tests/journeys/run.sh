#!/bin/sh
# Runs the five journeys, then the cross-screen check (seams), on the served app; exit 0 only when all pass.
# Needs: the app served (BASE, default http://127.0.0.1:8485/) and PW (playwright-core index.js) or `npm install`.
cd "$(dirname "$0")/../.." || exit 1
LOGS="${LOGS:-${TMPDIR:-/tmp}/design-rules-logs}"; mkdir -p "$LOGS"
fails=0
for t in tests/journeys/j1.mjs tests/journeys/j2.mjs tests/journeys/j3.mjs tests/journeys/j4.mjs tests/journeys/j5.mjs; do
  ALL_SCENES=1 node "$t" > "$LOGS/$(basename "$t").log" 2>&1; rc=$?
  echo "$t exit $rc | $(tail -1 "$LOGS/$(basename "$t").log")"
  [ $rc -ne 0 ] && fails=$((fails+1))
done
echo "JOURNEYS: $fails failed of 5"
ALL_SCENES=1 node tests/seams.mjs > "$LOGS/seams.mjs.log" 2>&1; src=$?
echo "tests/seams.mjs exit $src | $(tail -1 "$LOGS/seams.mjs.log")"
[ $src -ne 0 ] && fails=$((fails+1))
exit $fails
