#!/usr/bin/env python3
"""Checks a scenes file and its styles against docs/SCENE-SPEC.md. It reads, it changes nothing.
  python3 -I scripts/check_scenes.py <scenes.js> <styles.css> ID [ID ...]      last line: RESULT: PASS|FAIL, ..."""
import io, json, re, subprocess, sys
js, css, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
node = "const w={};new Function('window',require('fs').readFileSync(process.argv[1],'utf8'))(w);const k=Object.keys(w).find(x=>/^SCENES/.test(x));process.stdout.write(JSON.stringify(w[k]||{}))"
r = subprocess.run(["node", "-e", node, js], capture_output=True, text=True)
faults = []
try: S = json.loads(r.stdout)
except Exception: S = {}; faults.append("the scenes file does not load: " + (r.stderr or r.stdout)[:200])
C = io.open(css, encoding="utf-8").read()
for i in ids:
    cls = "sc-" + i.lower().replace("-", "")
    s = S.get(i)
    if not s: faults.append("%s: no entry" % i); continue
    h, sen, per = s.get("html", ""), s.get("sentence", ""), s.get("period", 0)
    if not (2800 <= per <= 3600): faults.append("%s: period %s is outside 2800 to 3600" % (i, per))
    n = len(sen.split())
    if not (4 <= n <= 25): faults.append("%s: the sentence has %d words" % (i, n))
    if re.search(r"\bshould\b|[A-Z]{3,}-\d", sen): faults.append("%s: the sentence holds 'should' or a rule id" % i)
    if not re.match(r'\s*<div class="(mini|dia) %s[" ]' % cls, h): faults.append("%s: the root is not <div class=\"mini|dia %s\">" % (i, cls))
    taken = re.findall(r'class="[^"]*\b(gh|item|stage|scene|seg|verdict|clock|side|main|top|nav|toast|note|notes|rail|list|cols|app)\b', h)
    if taken: faults.append("%s: a class name of the page is used inside the scene: %s" % (i, sorted(set(taken))))
    bad = re.findall(r"<(button|a|input|select|textarea|img|script|iframe|video)\b", h)
    if bad: faults.append("%s: forbidden elements %s" % (i, sorted(set(bad))))
    if re.search(r'\sid="|\son\w+="|style="[^"]*url\(', h): faults.append("%s: an id, an event handler or a url in the piece" % i)
    block = "\n".join(l for l in C.split("\n") if cls in l)
    if ".is-wrong ." + cls not in block or ".is-right ." + cls not in block: faults.append("%s: the styles lack a wrong or a right state" % i)
    loose = [l.strip()[:60] for l in C.split("\n") if l.strip() and not l.strip().startswith(("/*", "@keyframes", "}", "from", "to", "0%", "100%")) and "{" in l and not re.search(r"\.sc-[a-z0-9]+", l.split("{")[0]) and not re.match(r"\s*\d+%", l)]
    if loose: faults.append("styles with a selector that is not scoped to a scene: %s" % loose[:3])
    if re.search(r"@import|url\(|position:\s*fixed", block): faults.append("%s: @import, url() or position fixed in the styles" % i)
for f in faults: print("FAULT", f)
print("RESULT: %s, %d scenes checked, %d faults" % ("PASS" if not faults else "FAIL", len(ids), len(faults)))
sys.exit(0 if not faults else 1)
