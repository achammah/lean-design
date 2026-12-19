"""Stand-in for the engine and the rules service while the real ones are missing.

It answers with a fixture that has the exact shape of the contract. It is built from a real
result of an earlier shape (server/fixtures/demo_result_old.json). Every assessment it returns
says `"demo": true`. Nothing outside server/ports.py knows whether the engine is real.
"""
from __future__ import annotations

import json
import os
import random
import re
import time
from datetime import datetime
from pathlib import Path

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "demo_result_old.json"
STATUS = {"hidden": "not_visible", "follows": "kept", "partly": "partly", "breaks": "broken", "unsure": "unsure"}
KIND_NAMES = {"top-bar": "Top bar", "side-nav": "Side navigation", "tabs": "Tabs", "table": "Table", "card": "Card",
              "form": "Form", "header": "Header", "footer": "Footer", "list": "List", "button": "Button"}
MARK_LABELS = {"bar": "Against the best of its category", "clear": "How clear it is", "order": "How well it is ordered",
               "calm": "How calm it is", "craft": "How well it is made"}
_old: dict | None = None


def _load() -> dict:
    global _old
    if _old is None:
        _old = json.loads(FIXTURE.read_text())
    return _old


def _word(v: float) -> str:
    return "at the bar" if v >= 2.7 else "close" if v >= 2.2 else "partly" if v >= 1.5 else "far"


def _overlap(a, b) -> bool:
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def _pick(rows, i=0):
    r = rows[i]
    return {"id": r[0], "name": r[1], "p": round(r[3], 4)}


def _say(rid: str) -> str:
    try:
        from . import service
        return service.rule_say(rid)
    except Exception:
        return ""


def build_assessment(size=None) -> dict:
    old = _load()
    # verdicts
    verdicts = {}
    for rid, v in old["rules"].items():
        verdicts[rid] = {"v": STATUS[v["s"]], "p": round(v.get("t", 0.0) or 0.0, 4), "yes": {}, "cut": {}, "seen": v.get("seen", ""),
                         "where": v.get("where", []), "improvement": None, "_w": v.get("w", 1), "_change": v.get("change", ""), "_gain": v.get("gain", "")}
    # frames
    frames = []
    for i, c in enumerate(old["components"]):
        frames.append({"id": i, "kind": c["k"], "name": KIND_NAMES.get(c["k"], c["k"].replace("-", " ").capitalize()), "level": "organism",
                       "box": c["box"], "p": c["p"], "found": c["p"], "layout": c.get("layout"), "layout_name": c.get("lname"),
                       "set": c.get("set"), "parent": None,
                       "atoms": [{"kind": a["a"], "text": a.get("t", ""), "box": a["box"], "p": a["p"]} for a in c.get("atoms", [])],
                       "improvements": []})
    # improvements: one per old fault finding, ranked by its old size
    faults = sorted([f for f in old["findings"] if f["kind"] == "fault"], key=lambda f: -f.get("s", 0))
    improvements = []

    def level(rank):
        return "first" if rank <= 3 else "then" if rank <= 12 else "detail"

    for f in faults:
        rules = list(dict.fromkeys(f.get("rules") or [f["rule"]]))
        improvements.append({"id": len(improvements) + 1, "rank": len(improvements) + 1, "level": "", "title": f["title"], "seen": f["seen"],
                             "change": f["change"], "gain": f["gain"], "rules": rules, "where": f["where"], "frames": [], "from": "judged",
                             "p": 0.9})
    # exhaustive: every broken or partly verdict names an improvement
    for rid, v in verdicts.items():
        if v["v"] in ("broken", "partly"):
            hit = next((im for im in improvements if rid in im["rules"]), None)
            if hit is None:
                hit = {"id": len(improvements) + 1, "rank": len(improvements) + 1, "level": "", "title": f"{rid}: " + (v["_change"] or v["seen"])[:70],
                       "seen": v["seen"], "change": v["_change"] or "Change this part as the rule says.", "gain": v["_gain"] or "The rule is kept.",
                       "rules": [rid], "where": v["where"], "frames": [], "from": "measured", "p": v["p"] or 0.8}
                improvements.append(hit)
            v["improvement"] = hit["id"]
    # points: linear. A broken rule loses its whole weight, a partly kept one half; each belongs to ONE improvement,
    # so the score and the points of all improvements add to 100.
    apply_w = sum(old["rules"][r].get("w", 1) for r, v in verdicts.items() if v["v"] in ("kept", "partly", "broken"))
    loss = {im["id"]: 0.0 for im in improvements}
    for rid, v in verdicts.items():
        if v["v"] in ("broken", "partly") and v["improvement"] in loss:
            loss[v["improvement"]] += old["rules"][rid].get("w", 1) * (1.0 if v["v"] == "broken" else 0.5) * 100 / apply_w
    for im in improvements:
        im["points"] = round(loss[im["id"]], 1)
        im.update(name=im["title"], now=im["seen"], do=im["change"], done=im["gain"], why="", also=[], figure=None,
                  rule={"id": im["rules"][0], "say": _say(im["rules"][0])})
    improvements.sort(key=lambda im: (-im["points"], im["rank"]))
    renum = {im["id"]: n for n, im in enumerate(improvements, start=1)}
    for v in verdicts.values():
        if v["improvement"] is not None:
            v["improvement"] = renum[v["improvement"]]
    for n, im in enumerate(improvements, start=1):
        im["id"] = im["rank"] = n
        im["level"] = level(n)
        im["frames"] = [f["id"] for f in frames if any(_overlap(f["box"], w) for w in im["where"])]
        for fid in im["frames"]:
            frames[fid]["improvements"].append(im["id"])
    for v in verdicts.values():
        for k in ("_w", "_change", "_gain"):
            v.pop(k, None)
    good = [{"title": f["title"], "seen": f["seen"], "rules": f.get("rules") or [f["rule"]], "where": f["where"]}
            for f in old["findings"] if f["kind"] == "good"]
    tally = {"broken": 0, "partly": 0, "kept": 0, "not_visible": 0, "unsure": 0}
    kept_w = apply_w = 0.0
    for rid, v in verdicts.items():
        if v["v"] in tally:
            tally[v["v"]] += 1
        w = old["rules"][rid].get("w", 1)
        if v["v"] in ("kept", "partly", "broken"):
            apply_w += w
            kept_w += w * {"kept": 1.0, "partly": 0.5, "broken": 0.0}[v["v"]]
    score = round(100 * kept_w / apply_w, 1) if apply_w else 0.0
    drawing = Engine().draw("r(a, b)", 160)
    for f in frames:
        f["svg"] = drawing if f["layout"] else ""
    marks = {k: {"v": round(v, 1), "of": 3, "word": _word(v), "label": MARK_LABELS[k]} for k, v in old["scores"].items()}
    now = datetime.now()
    return {"id": now.strftime("%m%d-%H%M%S-") + "%04x" % random.randrange(65536), "at": now.strftime("%Y-%m-%d %H:%M"),
            "size": list(size or old["size"]), "seconds": 0.0, "cost": 0.0, "system": "lean", "demo": True,
            "models": {"frames": "demo", "names": "demo", "writer": None},
            "screen": dict(_pick(old["screen"]), svg=""), "frame": dict(_pick(old["frame"]), svg=drawing), "arrangement": dict(_pick(old["arrangement"]), svg=drawing), "device": old["device"][0],
            "timings": {"layout": 0.0, "words": 0.0, "frames": 0.0, "names": 0.0, "atoms": 0.0, "tagging": 0.0, "decide": 0.0, "words_reader": "demo"},
            "unit": {"value": 1.0, "sure": 0.0, "how": "demo: no page width was read"},
            "score": score, "marks": marks, "tally": tally, "frames": frames, "improvements": improvements, "good": good, "verdicts": verdicts}


class Engine:
    """Same functions as the real `engine` package (contract: engine)."""
    is_demo = True

    def assess(self, image, emit=lambda e: None, *, system: str = "lean", writer: str | None = None) -> dict:
        t0 = time.time()
        total = float(os.environ.get("LEAN_FAKE_DELAY", "0") or 0)  # seconds the whole reading is spread over; 0 = at once
        a = build_assessment(image.size)
        a["system"] = system
        a["models"]["writer"] = writer
        ev: list = [{"stage": "frames"}, {"size": a["size"]}, {"edges": []},
                    {"words": [{"text": at["text"], "box": at["box"]} for f in a["frames"] for at in f["atoms"] if at["text"]]},
                    {"layout": a["arrangement"]}]
        ev += [{"part": {k: v for k, v in f.items() if k not in ("atoms", "improvements")}} for f in a["frames"]]
        ev += [{"stage": "names"}, {"name": a["screen"]}]
        ev += [{"atoms": {"id": f["id"], "list": f["atoms"]}} for f in a["frames"]]
        ev += [{"stage": "rules"}, {"rules": sum(1 for v in a["verdicts"].values() if v["v"] != "not_visible")}]
        ev += [{"judged": {"rule": rid, "v": v["v"], "where": v["where"]}} for rid, v in a["verdicts"].items() if v["v"] != "not_visible"]
        ev += [{"strength": g} for g in a["good"]]
        ev += [{"stage": "improvements"}] + [{"finding": im} for im in a["improvements"]]
        step = total / len(ev) if total else 0
        for e in ev:
            if step:
                time.sleep(step)
            emit(e)
        a["seconds"] = round(time.time() - t0, 2)
        return a

    def frames(self, image, emit=lambda e: None) -> list:
        return [{"kind": f["kind"], "box": f["box"], "p": f["p"]} for f in build_assessment(image.size)["frames"]]

    def draw(self, line: str, width: int = 320) -> str:
        if not re.fullmatch(r"[a-z]\([^()]*(\([^()]*\)[^()]*)*\)", (line or "").strip()):
            raise ValueError("The line is not an arrangement. Use letters and brackets, for example r(icon, c(title!, body), button).")
        h = int(width * 0.35)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" width="{width}" height="{h}">'
                f'<rect x="1" y="1" width="{width-2}" height="{h-2}" rx="8" fill="none" stroke="#888"/>'
                f'<text x="{width//2}" y="{h//2}" text-anchor="middle" font-size="11" fill="#888">demo drawing</text></svg>')

    def read_layout(self, image, level: str) -> dict:
        return {"line": "r(icon, c(title!, body), button)", "kind": "list-item", "name": "Row with icon, two lines and a button", "p": 0.5}


def _subject(rid: str) -> str:
    return rid.split("-")[0].lower()


class Rules:
    """Same functions as the real `rulesvc` package (contract: rulesvc). The reads come from the real package when it can be
    imported (they need no Lean); without it, from the fixture. check and save are demo: no proof runs, nothing is written."""
    is_demo = True

    def _real(self):
        try:
            import importlib
            m = importlib.import_module("rulesvc")
            return m if all(hasattr(m, n) for n in ("list_rules", "get_rule", "subjects")) else None
        except Exception:
            return None

    def list_rules(self) -> list:
        m = self._real()
        if m:
            return m.list_rules()
        return [{"id": rid, "title": f"Rule {rid}", "subject": _subject(rid), "weight": v.get("w", 1)} for rid, v in _load()["rules"].items()]

    def get_rule(self, rid: str) -> dict:
        m = self._real()
        if m:
            return m.get_rule(rid)
        v = _load()["rules"].get(rid)
        if v is None:
            raise KeyError(rid)
        return {"id": rid, "title": f"Rule {rid}", "subject": _subject(rid), "rule": "(demo) The real rule text comes with the rules service.",
                "test": "", "wrong": "", "right": "", "weight": v.get("w", 1), "values": [], "refs": []}

    def subjects(self) -> list:
        m = self._real()
        if m:
            return m.subjects()
        return sorted({_subject(r) for r in _load()["rules"]})

    def check(self, draft: dict, emit=lambda e: None) -> dict:
        steps = []
        for s in ("write", "numbers", "references", "contradictions", "build"):
            emit({"step": s, "state": "run", "text": f"(demo) {s}", "with": []})
            st = {"step": s, "state": "pass", "text": f"(demo) {s} skipped: the Lean proof is not available", "with": []}
            emit(st)
            steps.append(st)
        return {"ok": True, "demo": True, "seconds": 0.0, "steps": steps, "conflicts": [], "log": "demo: no Lean proof was run"}

    def save(self, draft: dict, emit=lambda e: None) -> dict:
        proof = self.check(draft, emit)
        return {"saved": False, "proof": proof, "rule": draft, "demo": True, "reason": "demo: the rules service is not installed, nothing was written"}


class Examples:
    """Same functions as the package `examples` (contract B): an empty index answers zeros."""
    is_demo = True

    def for_rule(self, rid: str, v: str | None = None, limit: int = 12, offset: int = 0) -> dict:
        return {"kept": 0, "broken": 0, "items": []}

    def counts(self) -> dict:
        return {}


def _draft(drafts, emit=lambda e: None):
    """Demo of rulesvc.draft: the five lines of the contract, empty, with no model and no Lean."""
    emit({"limits": []})
    emit({"measures": []})
    emit({"near": []})
    emit({"lean": {"ok": True, "clashes": [], "demo": True}})
    return {"seconds": 0.0}


Rules.draft = staticmethod(_draft)
engine = Engine()
rules = Rules()
examples = Examples()
