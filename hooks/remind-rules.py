#!/usr/bin/env python3
"""Optional PostToolUse hook (Write|Edit). After a screen file is written, remind
the agent to run the Lean Design check unless <page>.rules.md is newer than the page."""
import json, os, sys

SCREEN = (".html", ".css", ".tsx", ".jsx", ".vue", ".svelte")

def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    path = (data.get("tool_input") or {}).get("file_path") or ""
    if not path.endswith(SCREEN) or path.endswith(".rules.md"):
        return 0
    stem = os.path.splitext(path)[0]
    rules = stem + ".rules.md"
    try:
        if os.path.getmtime(rules) >= os.path.getmtime(path):
            return 0
    except OSError:
        pass
    msg = ("Lean Design: " + os.path.basename(path) + " changed and " + os.path.basename(rules)
           + " was not written since. Before you show this page, run the lean-design check: "
           "walk the Objective test of each rule you read, fix what fails, write " + rules + ".")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                              "additionalContext": msg}}))
    return 0

sys.exit(main())
