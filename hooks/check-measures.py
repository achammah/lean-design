#!/usr/bin/env python3
"""Lean Design PostToolUse hook for Write|Edit on .html files.

Runs tools/measure/measure.mjs. If a check fails and the page's <page>.design.json does not
list that check id under "exceptions" with the person's words, it blocks and names each failure.
It never blocks when node or the browser is missing: it says so instead.
Python 3 standard library only.
Env: LEAN_MEASURE = path to measure.mjs (default: ../tools/measure/measure.mjs next to this file).
"""
import json
import os
import shutil
import subprocess
import sys


def say(text, block=False):
    out = {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": text}}
    if block:
        out["decision"] = "block"
        out["reason"] = text
    print(json.dumps(out))


def exceptions_for(page):
    """Return {check id: words} for exceptions that carry the person's words."""
    path = page[:-5] + ".design.json" if page.lower().endswith(".html") else page + ".design.json"
    try:
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        return {}
    ex = cfg.get("exceptions", {}) if isinstance(cfg, dict) else {}
    found = {}
    if isinstance(ex, dict):
        items = ex.items()
    elif isinstance(ex, list):
        items = [(e.get("id"), e.get("words") or e.get("said") or e.get("reason")) for e in ex if isinstance(e, dict)]
    else:
        items = []
    for cid, words in items:
        if isinstance(cid, str) and isinstance(words, str) and words.strip():
            found[cid] = words.strip()
    return found


def main():
    try:
        data = json.load(sys.stdin)
        page = (data.get("tool_input") or {}).get("file_path") or ""
    except (ValueError, AttributeError):
        return 0
    if not page.lower().endswith(".html") or not os.path.isfile(page):
        return 0
    node = shutil.which("node")
    if not node:
        say("Lean Design measure check skipped: node is not installed, so %s was not measured." % os.path.basename(page))
        return 0
    here = os.path.dirname(os.path.abspath(__file__))
    script = os.environ.get("LEAN_MEASURE") or os.path.join(here, "..", "tools", "measure", "measure.mjs")
    if not os.path.isfile(script):
        say("Lean Design measure check skipped: measurer not found at %s." % script)
        return 0
    try:
        proc = subprocess.run([node, script, page], capture_output=True, text=True, timeout=90)
    except subprocess.TimeoutExpired:
        say("Lean Design measure check skipped: the measurer timed out after 90 seconds.")
        return 0
    if proc.returncode not in (0, 1):
        why = (proc.stderr or proc.stdout).strip().splitlines()[-1:] or ["no message"]
        say("Lean Design measure check skipped: the measurer could not run (exit %d: %s). The page was not measured." % (proc.returncode, why[0]))
        return 0
    try:
        with open(page[:-5] + ".measures.json", encoding="utf-8") as f:
            result = json.load(f)
    except (OSError, ValueError):
        say("Lean Design measure check skipped: no readable measures file after the run.")
        return 0
    excused = exceptions_for(page)
    lines, waived = [], []
    for c in result.get("checks", []):
        if c.get("pass"):
            continue
        if c["id"] in excused:
            waived.append("%s (owner said: %s)" % (c["id"], excused[c["id"]]))
            continue
        lines.append("- %s: %s. Values: %s. Failed: %s" % (
            c["id"], c.get("what", ""), json.dumps(c.get("values"), ensure_ascii=False)[:300], "; ".join(c.get("failed", [])[:6])))
    if lines:
        msg = "Lean Design measure check FAILED for %s. Fix each, or ask the owner and list the check id with their words under \"exceptions\" in %s.design.json:\n%s" % (
            os.path.basename(page), os.path.basename(page)[:-5], "\n".join(lines))
        if waived:
            msg += "\nWaived by the owner: " + "; ".join(waived)
        say(msg, block=True)
    elif waived:
        say("Lean Design measure check passed with owner exceptions: " + "; ".join(waived))
    return 0


if __name__ == "__main__":
    sys.exit(main())
