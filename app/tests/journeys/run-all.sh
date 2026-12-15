#!/bin/sh
# Runs every journey green, then each journey under each planted fault; logs to the folder given as $1.
# Usage: PW=<playwright-core index.js> sh tests/journeys/run-all.sh <log folder>
mkdir -p "$1" && cd "$(dirname "$0")/../.." || exit 1
for j in 1 2 3 4 5; do node tests/journeys/j$j.mjs > "$1/j$j.green.log" 2>&1; echo "j$j green exit $?"; done
for f in $(grep -o "^  '[a-z-]*'" tests/journeys/faults.mjs | tr -d " '"); do for j in 1 2 3 4 5; do FAULT=$f node tests/journeys/j$j.mjs > "$1/j$j.$f.log" 2>&1; echo "j$j $f exit $? | $(tail -1 "$1/j$j.$f.log" | cut -c1-100)"; done; done
