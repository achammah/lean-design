#!/usr/bin/env python3
"""Reads the rule files of a rules folder (default: ../rules, the public rule texts) and prints or writes their rules as data.
Set the folder with the environment variable RULES_DIR (a path).
  python3 -I scripts/rules_data.py app                     writes data/rules.js (the file the app loads); the version is the short hash of the rule files
  python3 -I scripts/rules_data.py show ID [ID ...]        the rule sentence and both examples of the named rules
  python3 -I scripts/rules_data.py all OUT.js              writes every rule the same way
  python3 -I scripts/rules_data.py sample OUT.js ID [...]  writes window.RULES_SRC = {id: {...}} with the word-for-word texts"""
import glob, hashlib, io, json, os, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES_DIR = os.path.abspath(os.environ.get("RULES_DIR") or os.path.join(HERE, "..", "rules"))
def version():
    h = hashlib.sha256()
    for f in sorted(glob.glob(os.path.join(RULES_DIR, "*.md"))):
        h.update(os.path.basename(f).encode("utf-8") + b"\0" + open(f, "rb").read() + b"\0")
    return h.hexdigest()[:10]
GROUPS = {"AFFORD": "Actions", "CRAFT": "Craft", "COLOR": "Colour", "COPY": "Copy", "XCON": "Consistency", "DATA": "Data and money",
          "DENS": "Density", "DEPTH": "Depth", "DLG": "Dialogs", "EMPTY": "Empty states", "ERR": "Errors and undo",
          "FEED": "Feedback and motion", "FORM": "Forms", "GEST": "Grouping", "HIER": "Hierarchy", "LAY": "Layout",
          "NAV": "Navigation", "PERF": "Speed", "METH": "Review method", "SPACE": "Spacing", "TABLE": "Tables and lists", "TYPE": "Typography",
          "CHOICE": "Layout choice", "SHOW": "Sites", "A11Y": "Accessibility", "LOC": "Languages", "GEN": "Assistant", "DIAG": "Diagrams", "COMP": "Component layout"}
def rules():
    out = {}
    for f in sorted(glob.glob(os.path.join(RULES_DIR, "*.md"))):
        t = io.open(f, encoding="utf-8").read()
        for m in re.finditer(r"^### ([A-Z0-9]+-\d+) — (.*?)\n(.*?)(?=^### |\Z)", t, flags=re.M | re.S):
            rid, title, body = m.group(1), m.group(2).strip(), m.group(3)
            def part(label):
                p = re.search(r"^\*\*" + label + r"\.?\*\*\.?\s*(.*?)(?=^\*\*[^\n]{1,40}\*\*|\Z)", body, flags=re.M | re.S)
                return p.group(1).strip() if p else ""
            out[rid] = {"id": rid, "title": title, "group": GROUPS[rid.split("-")[0]], "file": os.path.basename(f),
                        "rule": part("Rule"), "wrong": part("✗ WRONG"), "right": part("✓ RIGHT"), "full": ("### %s — %s\n" % (rid, title)) + body.strip()}
    return out
if __name__ == "__main__":
    R = rules()
    if sys.argv[1] == "show":
        for i in sys.argv[2:]:
            r = R[i]; print("== %s — %s [%s]\nRULE: %s\nWRONG: %s\nRIGHT: %s\n" % (i, r["title"], r["group"], r["rule"][:900], r["wrong"][:520], r["right"][:520]))
    elif sys.argv[1] == "all":
        counts = {}
        for r in R.values(): counts[r["group"]] = counts.get(r["group"], 0) + 1
        io.open(sys.argv[2], "w", encoding="utf-8").write("window.RULES_SRC = %s;\nwindow.GROUP_COUNTS = %s;\nwindow.RULE_TOTAL = %d;\n" % (json.dumps(R, ensure_ascii=False), json.dumps(counts, ensure_ascii=False), len(R)))
        print("wrote", sys.argv[2], len(R), "rules")
    elif sys.argv[1] == "app":
        counts = {}
        for r in R.values(): counts[r["group"]] = counts.get(r["group"], 0) + 1
        ver = version()
        io.open(os.path.join(HERE, "data", "rules.js"), "w", encoding="utf-8").write("window.RULES_SRC = %s;\nwindow.GROUP_COUNTS = %s;\nwindow.RULE_TOTAL = %d;\nwindow.RULES_VERSION = %s;\n" % (json.dumps(R, ensure_ascii=False), json.dumps(counts, ensure_ascii=False), len(R), json.dumps(ver)))
        io.open(os.path.join(HERE, "version"), "w", encoding="utf-8").write(ver + "\n")  # src/shell.js asks for `version` (relative) to see a new build; a static server must answer it, or the browser logs a 404
        print("wrote data/rules.js", len(R), "rules, version", ver, "and version")
    elif sys.argv[1] == "sample":
        pick = {i: R[i] for i in sys.argv[3:]}
        counts = {}
        for r in R.values(): counts[r["group"]] = counts.get(r["group"], 0) + 1
        io.open(sys.argv[2], "w", encoding="utf-8").write("window.RULES_SRC = %s;\nwindow.GROUP_COUNTS = %s;\nwindow.RULE_TOTAL = %d;\n" % (json.dumps(pick, ensure_ascii=False, indent=1), json.dumps(counts, ensure_ascii=False), len(R)))
        print("wrote", sys.argv[2], len(pick), "rules of", len(R))
