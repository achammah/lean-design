#!/usr/bin/env python3
"""Rules that are written in the source and not yet in ../rules (their proofs are not built yet): python3 -I scripts/pending_rules.py <edits.json> [...]
Writes data/rules-new.js, which adds them to the rules of the app with the mark "new". After the proof build, run rules_data.py and this file with no argument: it keeps the entries already in data/rules-new.js that the proofs do not hold yet and drops those that are now in the rule files (proven), so a rule waits in the app, marked "new", until its proof is built and then folds into rules.js by itself. Edit files, when given, add or replace entries."""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import rules_data as D
G = D.GROUPS; have = D.rules(); out = {}
_old = os.path.join(D.HERE, "data", "rules-new.js")
if os.path.exists(_old):  # the entries that wait for their proof stay; the proven ones are in rules.js now
    _m = re.search(r"Object\.assign\(window\.RULES_SRC, (\{.*\})\); window\.RULE_TOTAL", io.open(_old, encoding="utf-8").read(), re.S)
    if _m: out = {k: v for k, v in json.loads(_m.group(1)).items() if k not in have}
flat = lambda t: re.sub(r"\{\{ref ([A-Z0-9]+-\d+)\}\}", r"\1", re.sub(r"\{\{(?:num|val)[^|]*\| ?([^}]*?)\}\}", lambda m: m.group(1), t))
NAME = {"rule": "Rule", "grounding": "Grounding", "test": "Objective test", "wrong": "✗ WRONG", "right": "✓ RIGHT", "crop": "Crop", "score": "Score", "weight": "Weight"}
for f in sys.argv[1:]:
    E = json.load(io.open(f, encoding="utf-8")); V = {}
    for e in E:
        if e["op"] == "value": V[e["id"]] = "/".join(str(x[0]) if len(x) == 1 else " to ".join(map(str, x)) for x in e["forms"])
    val = lambda t: re.sub(r"\{\{val (\w+) \d+ \| ?([^}]*?)\}\}", lambda m: re.sub("⟨0⟩", V.get(m.group(1), "").split("/")[0], m.group(2)), t)
    for e in E:
        if e["op"] != "add-rule" or e["id"] in have: continue
        P = {}; body = []
        for s in e["sections"]:
            h = flat(val(s.get("head", ""))).strip(); L = ["- " + flat(val(x if isinstance(x, str) else " ".join(map(str, x[1:])))) for x in s.get("lines", []) if not (isinstance(x, list) and x[0] == "plain")]
            P[s["kind"]] = h; body.append("**%s.** %s%s" % (NAME.get(s["kind"], s["kind"]), h, "".join("\n" + l for l in L)))
        out[e["id"]] = dict(id=e["id"], title=e["title"], group=G[e["id"].split("-")[0]], file="", rule=P.get("rule", ""), wrong=P.get("wrong", ""), right=P.get("right", ""), full="### %s — %s\n%s" % (e["id"], e["title"], "\n".join(body)), new=True)
io.open(os.path.join(D.HERE, "data", "rules-new.js"), "w", encoding="utf-8").write("if (window.RULES_SRC) { Object.assign(window.RULES_SRC, %s); window.RULE_TOTAL = Object.keys(window.RULES_SRC).length;\n(function () { const c = {}; Object.values(window.RULES_SRC).forEach((r) => { c[r.group] = (c[r.group] || 0) + 1; }); window.GROUP_COUNTS = c; })(); }\n" % json.dumps(out, ensure_ascii=False))
print("wrote data/rules-new.js,", len(out), "rules:", " ".join(sorted(out)))
