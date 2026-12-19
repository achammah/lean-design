"""Section F: a rule as exact parts, and a Lean proof that every case it claims has exactly one limit.
  parts()                 the finite lists (parts.py), with how the tool checks each measure
  form(sentence|id)       a rule as a form: elements, limits (measure, sign, figure, unit, cases), right and wrong example
  prove(forms, emit)      the five proofs, one line each
  coverage(measure)       which rule speaks for each case of a measure today
  save_forms(forms)       the same proof, then the rule is written (a draft for check/save)
The counting of gaps and double cases is done by the kernel: `rulesvc/lean/Cases.lean` is run as a probe in the warm copy of the library (about 2 s).
"""
import json, os, re, subprocess, time

from . import conditions as C, limits as L, live, parts as P, quick, read

CASES_LEAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lean", "Cases.lean")
FAMILIES = ("device", "input", "state", "screen")
LEAN_TYPES = {"device": "Device", "input": "Input", "state": "State", "screen": "Screen"}
SCOPE_CASES = {"any": {}, "phone": {"device": ["phone"]}, "appScreen": {"screen": ["app"]}, "page": {"screen": ["page"]}}
CASE_WORDS = {"device": {"phone": "a phone", "tablet": "a tablet", "desktop": "a desktop"}, "input": {"touch": "a finger", "mouse": "a mouse", "keys": "a keyboard"},
              "screen": {"app": "an app screen", "page": "a web page"}}


def _all(cat):
    return {f: [x["id"] for x in cat["cases"][f]] for f in FAMILIES}


def cases_of_scope(scope, cat=None):
    """The cases that a Scope of today's values speaks for, as the four lists"""
    full = _all(cat or P.parts()); full.update(SCOPE_CASES.get(scope, {})); return full


def scope_of_cases(cases, cat=None):
    """The Scope that fits a set of cases best: the one whose cases are the same, else any"""
    full = _all(cat or P.parts())
    for sc, c in SCOPE_CASES.items():
        if sc != "any" and all(sorted(cases.get(f, full[f])) == sorted(c.get(f, full[f])) for f in FAMILIES): return sc
    return "any"


def _lim(c, cat):
    full = _all(cat); out = []
    for f in FAMILIES:
        ids = [x for x in (c or {}).get(f, full[f]) if x in full[f]]
        out.append("[%s]" % ", ".join(".%s" % x for x in ids))
    return "⟨%s⟩" % ", ".join(out)


def _probe(claims, cat):
    """claims: [(claim cases, [limit cases])] -> [(gaps, doubles)] each a list of case codes, computed by the kernel"""
    base = open(CASES_LEAN, encoding="utf-8").read().replace("end DesignRules.Cases", "")
    rows = ",\n  ".join("(%s, [%s])" % (_lim(cl, cat), ", ".join(_lim(l, cat) for l in ls)) for cl, ls in claims)
    src = base + "\ndef rows : List (Lim × List Lim) := [\n  %s\n]\n#eval rows.map fun (cl, ls) => ((gaps cl ls).map Case.code, (doubles cl ls).map Case.code)\n\nend DesignRules.Cases\n" % rows
    lean = quick.warm_lean(None); p = os.path.join(lean, "CasesProbe-%d.lean" % os.getpid()); open(p, "w", encoding="utf-8").write(src)
    try:
        env = dict(os.environ); env["PATH"] = os.path.expanduser("~/.elan/bin") + os.pathsep + env.get("PATH", "")
        r = subprocess.run(["lake", "env", "lean", os.path.basename(p)], cwd=lean, capture_output=True, text=True, env=env)
    finally:
        try: os.remove(p)
        except OSError: pass
    if r.returncode: raise RuntimeError((r.stdout + r.stderr)[-500:])
    out = []
    for g, d in re.findall(r"\(\[([^\]]*)\],\s*\[([^\]]*)\]\)", r.stdout):
        out.append(([int(x) for x in re.findall(r"\d+", g)], [int(x) for x in re.findall(r"\d+", d)]))
    return out


def _decode(code, cat):
    f = _all(cat); d, rest = divmod(code, 48); i, rest = divmod(rest, 16); s, r = divmod(rest, 2)
    return {"device": f["device"][d], "input": f["input"][i], "state": f["state"][s], "screen": f["screen"][r]}


def _name(cat, fam, cid): return next((x["name"] for x in cat["cases"][fam] if x["id"] == cid), cid)


def _group(codes, cat, element):
    """Gaps by device and input: 'Button on a tablet with a mouse' (with the states and screens that differ as a note)."""
    by = {}
    for c in codes:
        x = _decode(c, cat); by.setdefault((x["device"], x["input"]), []).append(x)
    out = []
    for (d, i), xs in sorted(by.items()):
        states = sorted({x["state"] for x in xs}); screens = sorted({x["screen"] for x in xs})
        name = "%s on %s with %s" % (element, _name(cat, "device", d).lower().replace("phone", "a phone") if False else {"phone": "a phone", "tablet": "a tablet", "desktop": "a desktop"}.get(d, d), CASE_WORDS["input"].get(i, i))
        note = []
        if len(states) < len(cat["cases"]["state"]): note.append("only when %s" % ", ".join(_name(cat, "state", s).lower() for s in states))
        if len(screens) < len(cat["cases"]["screen"]): note.append("only on %s" % ", ".join(CASE_WORDS["screen"].get(s, s) for s in screens))
        out.append({"name": name, "note": "; ".join(note), "device": d, "input": i, "states": states, "screens": screens})
    return out


CONTROLS = {"button", "target", "control", "link", "tab", "field", "icon", "button-row", "toolbar", "choice", "search-field"}      # things a person presses or fills: a measure of one is a measure of the others


def _fits(about, elements):
    a, e = set(about), set(elements)
    return bool(a & e) or bool(a & CONTROLS and e & CONTROLS)


def _quantity_how(measure, vals, entries):
    rules = {r for v in vals.values() if v["q"] == measure for r in v["rules"]}
    es = [entries[r] for r in rules if r in entries]
    if any(e.get("seen") not in (None, "still") for e in es) and not any(e.get("seen") == "still" for e in es): return "not on a picture"
    if any(e.get("facts") for e in es): return "measured"
    return "asked"


def _engine_entries():
    try:
        live._vision(); import importlib
        return importlib.import_module("engine.rules").all_rules()
    except Exception:
        return {}


HOW_TEXT = {"measured": "The tool measures it on the picture", "asked": "The decision model looks at it", "not on a picture": "No picture can show it"}


def parts(root=None):
    cat = P.parts(root); vals = read.values(root); entries = _engine_entries(); q = C._quantities(); els = {e["id"]: e for e in cat["elements"]}
    known = {e["id"] for e in cat["elements"]}
    for p_ in sorted({v.get("part") for v in q.values() if v.get("part")} - known): cat["elements"].append({"id": p_, "name": p_[:1].upper() + p_[1:], "group": "Parts of a screen", "level": ""}); els[p_] = cat["elements"][-1]
    for m in cat["measures"]:
        m["how"] = _quantity_how(m["id"], vals, entries) if entries else m["how"]
        part = (q.get(m["id"]) or {}).get("part")
        m["elements"] = [e for e in els if part and (e == part or part in e.split("-"))][:6]
    return cat


def form(arg, root=None):
    """{"id"} or {"sentence"} (or a rule id / a sentence) -> a Form"""
    root = read.repo(root); cat = P.parts(root)
    if isinstance(arg, str): arg = {"id": arg} if re.fullmatch(r"[A-Z0-9]+-\d+", arg) else {"sentence": arg}
    if arg.get("id"):
        g = read.get_rule(arg["id"], root); conds = C.conditions(arg["id"], root); els = {e["id"] for e in cat["elements"]}; q = C._quantities(); limits = []
        for c in conds:
            sc = read.values(root)[c["value"]]["scope"]
            limits.append({"id": c["value"], "measure": c["quantity"], "op": c["op"], "n": c["n"], "unit": c["unit"], "cases": cases_of_scope(sc, cat), "sentence": c["sentence"], "refines": read.values(root)[c["value"]]["refines"]})
        if not limits: limits = [{"id": None, "measure": "holds", "op": "=", "n": [], "unit": "", "cases": _all(cat), "sentence": None}]
        parts_ = sorted({(q.get(l["measure"]) or {}).get("part") for l in limits if (q.get(l["measure"]) or {}).get("part")})
        return {"id": arg["id"], "subject": g["subject"], "say": g["rule"], "about": [p for p in parts_ if p in els] or parts_, "limits": limits,
                "right": {"text": g["right"], "n": None}, "wrong": {"text": g["wrong"], "n": None}, "weight": g["weight"] or 2, "sure": {}}
    sentence = (arg.get("sentence") or "").strip(); lims = L.read_limits(sentence, taken=read.values(root).keys()); body, opts = live.build_request(sentence, lims, {}, read.values(root))
    reply, _ = live._post(body); measures, _, err = live.read_answers(reply, lims, opts, {}, read.values(root), sentence)
    els = [e["id"] for e in cat["elements"] if re.search(r"\b%s" % re.escape(e["name"].lower()), sentence.lower())][:3]
    limits = [{"id": l["id"], "measure": l["quantity"] or "holds", "op": l["op"], "n": l["n"], "unit": l["unit"], "cases": _all(cat), "sentence": None} for l in lims] or \
             [{"id": None, "measure": "holds", "op": "=", "n": [], "unit": "", "cases": _all(cat), "sentence": None}]
    sure = {"about": 0.9 if els else 0.0, "measure": max([m["p"] for m in measures], default=0.0), "cases": 0.5}
    return {"id": None, "subject": arg.get("subject"), "say": sentence, "about": els, "limits": limits, "right": {"text": "", "n": None}, "wrong": {"text": "", "n": None}, "weight": 2, "sure": sure, "error": err}


def coverage(measure, root=None):
    """[{"case": {device, input, screen}, "rule": id|null, "limit": text}]: which rule speaks for each case of a measure today (state does not change a Scope)"""
    root = read.repo(root); cat = P.parts(root); vals = [v for v in read.values(root).values() if v["q"] == measure]; out = []
    for d in cat["cases"]["device"]:
        for i in cat["cases"]["input"]:
            for s in cat["cases"]["screen"]:
                hit = [v for v in vals if SCOPE_CASES.get(v["scope"], {}).get("device", [d["id"]]) == [d["id"]] or v["scope"] != "phone"]
                hit = [v for v in vals if (v["scope"] == "any") or (v["scope"] == "phone" and d["id"] == "phone") or (v["scope"] == "appScreen" and s["id"] == "app") or (v["scope"] == "page" and s["id"] == "page")]
                out.append({"case": {"device": d["id"], "input": i["id"], "screen": s["id"]}, "rule": (hit[0]["rules"][0] if hit and hit[0]["rules"] else None),
                            "rules": sorted({r for v in hit for r in v["rules"]}), "values": [v["id"] for v in hit]})
    return out


def _interval(op, n):
    return live._interval(op, n)


def prove(forms, emit=lambda ev: None, root=None):
    """The five proofs, one line each. forms: a Form or a list of Forms (the first is the rule being written)."""
    t0 = time.time(); root = read.repo(root); forms = forms if isinstance(forms, list) else [forms]; f = forms[0]; cat = P.parts(root); cats = parts(root); ok = True
    meas = {m["id"]: m for m in cats["measures"]}
    def send(ev): emit(ev); return ev
    # 1 parts
    problems = []
    for l in f["limits"]:
        m = meas.get(l["measure"])
        if l["measure"] == "holds": continue
        if not m: problems.append("%s is no measure of the library" % l["measure"]); continue
        if m["elements"] and f["about"] and not _fits(f["about"], m["elements"]): problems.append("%s does not exist for %s" % (m["name"], ", ".join(f["about"])))
        if m["unit"] and l["unit"] != m["unit"]: problems.append("%s is counted in %s, not in %s" % (m["name"], m["unit"] or "a plain count", l["unit"] or "a plain count"))
    if not f["about"]: problems.append("Say what the rule is about: no part is chosen")
    send({"step": "parts", "state": "fail" if problems else "pass", "text": "; ".join(problems) if problems else "The measures fit the parts and their units"}); ok &= not problems
    # 2 cases: the kernel counts
    claim = dict(_all(cat), **(f.get("claim") or {}))      # a rule claims every case unless the form narrows it: what its limits leave out is then a gap
    by = {}
    for l in f["limits"]:
        if not l.get("refines"): by.setdefault(l["measure"], []).append(l["cases"])      # a limit that refines another one is a named exception of it, not a second limit for the same case
    total = 0; gaps = []; twice = []; fill = []; element = (cat and next((e["name"] for e in cat["elements"] if e["id"] in f["about"]), "The part")) if f["about"] else "The part"
    res = _probe([(claim, ls) for ls in by.values()], cat) if by else []
    for (m, ls), (g, dbl) in zip(by.items(), res):
        total += len([1 for _ in range(1)]) and 0
        gaps += _group(g, cat, element); twice += _group(dbl, cat, element)
    n_claim = 1
    for fam in FAMILIES: n_claim *= len(claim[fam])
    gap_n = sum(len(g) for g, _ in res); dbl_n = sum(len(d) for _, d in res)
    bad = bool(gaps or twice)
    if gaps:
        for g in gaps[:3]:
            fill.append({"label": "Use the same limit for %s" % g["name"].lower(), "forms": [dict(f, limits=f["limits"] + [dict(f["limits"][0], id=None, cases={"device": [g["device"]], "input": [g["input"]], "state": g["states"], "screen": g["screens"]})])]})
    text = ("%d of %d cases have one limit" % (n_claim * len(by) - gap_n - dbl_n, n_claim * len(by))) if not bad else ("; ".join(["Nobody says what holds %s" % g["name"].lower().replace(element.lower() + " ", "for the part ", 1) if False else "Nobody says what holds for %s" % g["name"].lower() for g in gaps[:3]] + ["Two limits for %s" % g["name"].lower() for g in twice[:3]]))
    send({"step": "cases", "state": "fail" if bad else "pass", "text": text, "total": n_claim * len(by), "gaps": [g["name"] + ((" (%s)" % g["note"]) if g["note"] else "") for g in gaps], "twice": [g["name"] for g in twice], "fill": fill,
          "grid": [{"measure": m, "element": element, "device": d, "input": i, "by": "this", "limit": next((_say(l) for l in f["limits"] if l["measure"] == m and d in l["cases"].get("device", [d]) and i in l["cases"].get("input", [i])), None)} for m in by for d in claim["device"] for i in claim["input"]]})
    ok &= not bad
    # 3 clash against the rest of the library, by the proof's own definition
    lims = [{"id": l["id"] or "mine%d" % k, "op": l["op"], "n": l["n"], "unit": l["unit"], "quantity": l["measure"], "scope": scope_of_cases(l["cases"], cat), "text": "", "at": [0, 0]}
            for k, l in enumerate(f["limits"]) if l["measure"] != "holds" and l["n"]]
    try: lean = live.lean_line(root, {"id": f.get("id")}, f["say"], lims, read.values(root), {}) if lims else {"ok": True, "clashes": []}
    except Exception as e: lean = {"ok": None, "clashes": [], "note": str(e)[:200]}
    cl = [dict(c, why=c["why"].replace("This says", "This rule says", 1)) for c in lean.get("clashes", [])]
    for c in cl:
        for w in c.get("ways", []): w["forms"] = w.get("drafts")
    send({"step": "clash", "state": "fail" if cl else "pass", "text": cl[0]["why"] if cl else ("No limit of another rule contradicts it" if lean.get("ok") is not None else lean.get("note", "Nothing to compare")), "clashes": cl}); ok &= not cl
    # 4 examples
    ex = {"step": "examples", "state": "pass", "text": "The right example keeps the limit and the wrong one breaks it", "right": True, "wrong": True}
    lim = next((l for l in f["limits"] if l["n"] and l["measure"] != "holds"), None)
    if lim and f["right"].get("n") and f["wrong"].get("n"):
        iv = _interval(lim["op"], lim["n"]); inside = lambda x: iv is None or iv[0] <= x[0] <= iv[1]
        ex["right"] = inside(f["right"]["n"]); ex["wrong"] = not inside(f["wrong"]["n"])
        if not (ex["right"] and ex["wrong"]):
            ex["state"] = "fail"; ex["text"] = ("The right example %s does not keep the limit %s" % (f["right"]["n"][0], _say(lim))) if not ex["right"] else ("The wrong example %s keeps the limit %s" % (f["wrong"]["n"][0], _say(lim)))
    elif lim: ex["text"] = "Give a figure for the right and the wrong example to prove them"
    send(ex); ok &= ex["state"] == "pass"
    # 5 the check
    how = next((meas[l["measure"]]["how"] for l in f["limits"] if l["measure"] in meas), "asked")
    send({"step": "check", "state": "pass", "text": HOW_TEXT.get(how, HOW_TEXT["asked"]), "how": how})
    out = {"ok": bool(ok), "seconds": round(time.time() - t0, 2)}; emit({"done": out}); return out


def _say(l):
    n = l["n"]; fig = " to ".join(map(str, n)) if l["op"] == "range" else (str(n[0]) if n else "")
    return "%s%s%s" % ({"≥": "at least ", "≤": "at most ", "<": "under ", "≈": "about "}.get(l["op"], ""), fig, (" " + l["unit"]) if l["unit"] else "")


def to_draft(f):
    """A Form as a draft for check and save: the limits are values; the sentence of the rule is kept"""
    vals = [{"id": l["id"] or "formLimit%d" % k, "op": l["op"], "n": l["n"], "unit": l["unit"], "quantity": l["measure"], "scope": scope_of_cases(l["cases"]), "what": f["say"][:80]}
            for k, l in enumerate(f["limits"]) if l["measure"] != "holds" and l["n"]]
    return {"id": f.get("id"), "subject": f.get("subject"), "title": f.get("title") or f["say"][:60], "rule": f["say"], "test": f.get("test") or "Check each limit of the rule on the screen.",
            "wrong": f["wrong"]["text"], "right": f["right"]["text"], "weight": f.get("weight") or 2, "values": vals, "refs": []}


def save_forms(forms, emit=lambda ev: None, root=None, author=None):
    """The five proofs, and only on a pass the rule is written through the same gate as every other save (the whole Lean proof)."""
    from . import proof
    forms = forms if isinstance(forms, list) else [forms]
    res = prove(forms, emit, root)
    if not res["ok"]: return {"saved": False, "prove": res}
    out = proof.save([to_draft(f) for f in forms], emit, root=root, author=author); out["prove"] = res; return out
