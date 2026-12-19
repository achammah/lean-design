"""Real cases for draft(), with the real decision model, in a COPY of the repository (never the real source).
Run: python3 tests/rulesvc/live_cases.py      prints, for each draft, the seconds at which each of the five lines came and what each line said."""
import json, os, statistics, subprocess, sys, tempfile, time
HERE = os.path.dirname(os.path.abspath(__file__)); STUDIO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, STUDIO)
from rulesvc import read
real = read.repo(); tmp = tempfile.mkdtemp(prefix="rulesvc-live-"); root = os.path.join(tmp, "repo"); os.makedirs(root)
for d in ("lean", "rules"):
    subprocess.run(["cp", "-cR", os.path.join(real, d), os.path.join(root, d)], check=True)
os.environ["RULESVC_REPO"] = root
import rulesvc
S = "action-model-and-affordances"
CASES = [("a touch target", "Buttons are at most 20 px high."), ("b spacing", "Cards stand at least 16 px apart."),
         ("c same", "The gap inside a group must be smaller than the gap between two groups."), ("c same", "The main places of a phone app stand in a bar at the foot of the screen.")] + \
        [("d harmless", s) for s in ["Every icon button shows a text label when the pointer rests on it.", "Dates use the same format on every screen.", "A search field shows recent searches while it is empty.",
         "An error message says what the person can do next.", "A switch shows its state with more than colour.", "A table with more than 50 rows offers a filter.",
         "Section headings stay under 6 words.", "The first screen of an app says in one sentence what the app is for.", "A disabled button keeps its label readable.", "A long list shows how many items it holds."]]
total = []; rows = []
for kind, sentence in CASES:
    t = time.time(); got = rulesvc.draft([{"id": None, "subject": S, "rule": sentence}], lambda e: None)
    lean = got.get("lean") or {}
    row = {"kind": kind, "sentence": sentence, "seconds": {k[3:]: v for k, v in got.items() if k.startswith("at_")}, "done": (got.get("done") or {}).get("seconds"),
           "limits": [(l["text"], l["quantity"]) for l in got.get("limits", [])], "measures": [m["quantity"] for m in got.get("measures", [])],
           "near": [(n["id"], n["how"], n["p"]) for n in got.get("near", [])][:6], "lean_ok": lean.get("ok"), "clashes": [(c["with"], c["why"], [w["key"] for w in c["ways"]]) for c in lean.get("clashes", [])], "error": got.get("error")}
    rows.append(row); total.append(row["done"] or 0); print(json.dumps(row, ensure_ascii=False))
print("MEDIAN total seconds over %d drafts: %s" % (len(total), statistics.median(total)))
for line in ("limits", "measures", "near", "lean"):
    print("median seconds at line %s: %s" % (line, statistics.median(r["seconds"].get(line, 0) for r in rows)))
