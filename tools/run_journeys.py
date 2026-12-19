#!/usr/bin/env python3
"""Runs the journeys of the studio (studio/journeys) from the root of the repository.

    python3 tools/run_journeys.py [name ...]

A journey is the click path of a person through the studio, in headless WebKit. The runner
starts its own server with an empty data folder, so nothing of yours is changed. It needs Node
and playwright-core with its WebKit; set PLAYWRIGHT_CORE to its folder when it is not installed
beside the studio. The exit code is the result: 0 when every journey passes."""
import os
import subprocess
import sys

STUDIO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "studio")

if __name__ == "__main__":
    sys.exit(subprocess.call(["node", os.path.join("journeys", "run.cjs"), *sys.argv[1:]], cwd=STUDIO))
