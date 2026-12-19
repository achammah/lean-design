"""check and save: a draft is written into a COPY of lean/, the proof is built there, and what happens is told in steps."""
import contextlib, datetime, fcntl, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from . import read

REL = {"≥": "atLeast", "≤": "atMost", "=": "exactly", "range": "between", "<": "under", "≈": "about", "oneOf": "oneOf", "never": "never"}
SIGN = {"≥": "at least ", "≤": "at most ", "=": "", "range": "", "<": "under ", "≈": "about "}
WORDS = {1: "low", 2: "medium", 3: "high"}
SCOPE_WORDS = {"any": "any screen", "appScreen": "an app screen", "page": "a web page", "phone": "a phone"}
LEAN_FAIL = {  # the theorem that failed -> what it means for a designer
    "rule_count": "The count of rules in the proof does not match the rules written.",
    "every_id_once": "A rule id is missing from the list of ids or stands twice.",
    "core_sections": "A rule lacks one of its five sections: rule, grounding, test, wrong, right.",
    "ladder_not_in_rungs": "A score ladder does not rise from 0 to 10 with a pass line at 5.",
    "value_conflicts": "Two rules give different numbers for the same thing.",
    "every_value_cited": "A number is defined but no rule uses it.",
    "reference_count": "The count of links between rules does not match.",
    "citations_show_their_value": "A sentence shows a number other than the one it cites.",
}


def _lock_path(root): return os.path.join(tempfile.gettempdir(), "rulesvc-%s.lock" % hashlib.sha1(root.encode()).hexdigest()[:12])


@contextlib.contextmanager
def writer_lock(root):
    """One writer at a time: a second caller waits here until the first is done."""
    with open(_lock_path(root), "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try: yield
        finally: fcntl.flock(f, fcntl.LOCK_UN)


def _run(cmd, cwd, **kw):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, **kw)


def _tail(text, n=40): return "\n".join(text.strip().splitlines()[-n:])


def _clone(src, dst):
    """A copy that costs no disk: clonefile (cp -c) on a Mac, a plain copy where that fails."""
    r = _run(["cp", "-cR", src, dst], None)
    if r.returncode:
        _drop(dst); shutil.copytree(src, dst, symlinks=True)


def _drop(path):
    """Removes a folder that this module made itself (a temporary copy), never a folder of the repository."""
    shutil.rmtree(path, ignore_errors=True)


class Step:
    def __init__(self, emit, proof): self.emit = emit; self.proof = proof; self.t0 = time.time()

    def run(self, step, text): self._ev(step, "run", text)

    def ok(self, step, text, w=None): self._ev(step, "pass", text, w)

    def fail(self, step, text, w=None, conflicts=None, log=""):
        self._ev(step, "fail", text, w)
        if conflicts: self.proof["conflicts"] = conflicts
        if log: self.proof["log"] = _tail(log)
        self.proof["ok"] = False

    def _ev(self, step, state, text, w=None):
        ev = {"step": step, "state": state, "text": text, "with": list(w or []), "at": round(time.time() - self.t0, 1)}
        if state != "run": self.proof["steps"].append(ev)
        try: self.emit(ev)
        except Exception: pass


# ---------- the draft as edits
def _camel(stem): return "".join(p.capitalize() for p in stem.split("-"))


def _expand(text, values):
    """{name} in the words of a draft is the citation of a value of the draft"""
    def one(m):
        v = values.get(m.group(1))
        if not v or v.get("op") not in REL or not isinstance(v.get("n"), list): return m.group(0)
        unit = (" " + v["unit"].strip()) if (v.get("unit") or "").strip() else ""
        slots = v["form"] if v.get("form") else " to ".join("⟨%d⟩" % i for i in range(len(v["n"])))     # a decimal: "form" is the text of the figure with slots, n the digit runs
        return "{{val %s 0 | %s%s%s}}" % (v["id"], SIGN.get(v["op"], ""), slots, unit)
    return re.sub(r"\{(\w+)\}", one, text or "")


def _same_value(v, e):
    """the draft value says what the library already holds"""
    return v.get("op") == e["op"] and [int(x) for x in v.get("n") or []] == (e["forms"][0] if e["forms"] else []) and (v.get("unit") or "").strip() == e["unit"] and (v.get("refines") or None) == e["refines"] \
        and (v.get("scope") or e["scope"]) == e["scope"] and (v.get("quantity") or e["q"]) == e["q"]


def _value_problems(values, existing):
    """What is wrong with the numbers of a draft. A value that the library holds and the draft did not change is not judged again; a count may have an empty unit."""
    out = []
    for v in values:
        vid = v.get("id") or ""; n = v.get("n"); old = existing.get(vid)
        if old and _same_value(v, old): continue
        if not re.fullmatch(r"[a-z][A-Za-z0-9]{2,60}", vid): out.append(("numbers", "The number %r needs a name of letters that starts with a small letter, for example groupGapMin." % vid, []))
        if not (v.get("unit") or "").strip() and not v.get("count") and not (old and old["unit"] == ""):
            out.append(("numbers", "The number %s has no unit. Say what it measures: px, %%, s, ms, rows, words, ... (a plain count may say \"count\": true)." % (" to ".join(map(str, n)) if isinstance(n, list) and n else vid), []))
        if v.get("op") not in REL: out.append(("numbers", "The number %s needs a sign: ≥, ≤, =, <, range, ≈, oneOf or never." % vid, []))
        elif not isinstance(n, list) or not n or not all(isinstance(x, (int, float)) for x in n): out.append(("numbers", "The number %s needs its figures, for example [24]." % vid, []))
        elif v["op"] == "range" and len(n) != 2 and not v.get("form"): out.append(("numbers", "The range %s needs two figures: from and to." % vid, []))
        elif v["op"] in ("≥", "≤", "=", "<", "≈") and len(n) != 1 and not v.get("form"): out.append(("numbers", "The number %s needs one figure." % vid, []))
        elif any(float(x) != int(x) or x < 0 for x in n): out.append(("numbers", "The number %s must be a whole number of 0 or more; use a finer unit when you need a fraction." % vid, []))
    return out


def build_edits(draft, rules, root, author, today):
    """-> (edits, rule id, problems); a problem is (step, plain text, rules concerned)"""
    values = {v["id"]: v for v in draft.get("values") or [] if isinstance(v, dict) and v.get("id")}
    existing = read.values(root); problems = _value_problems(draft.get("values") or [], existing)
    origin = "rule service, %s, %s" % (today, author); edits = []
    if not problems:
        for v in values.values():
            old = existing.get(v["id"])
            if old and _same_value(v, old): continue
            forms = [[int(x) for x in v["n"]]]
            if old:   # a value of the library that the draft changes
                e = {"op": "set-value", "id": v["id"], "rel": REL[v["op"]], "forms": forms, "origin": origin}
                if (v.get("unit") or "").strip() or old["unit"] == "": e["unit"] = (v.get("unit") or "").strip()
                if v.get("scope"): e["scope"] = v["scope"]
                if v.get("quantity"): e["quantity"] = v["quantity"]
                if v.get("refines"): e["refines"] = v["refines"]
                edits.append(e)
            else:
                edits.append({"op": "value", "id": v["id"], "quantity": v.get("quantity") or v["id"], "scope": v.get("scope") or "any", "rel": REL[v["op"]],
                              "forms": forms, "unit": (v.get("unit") or "").strip(), "what": v.get("what") or draft.get("title") or v["id"],
                              "role": "norm", "refines": v.get("refines"), "origin": origin})
    rid = draft.get("id"); refs = draft.get("refs") or []
    bad = [r for r in refs if r not in rules]
    if bad: problems.append(("references", "%s points to %s, and no rule has that id." % (rid or "The new rule", ", ".join(bad)), bad))
    fields = {k: _expand(draft.get(k), values).strip() for k in ("rule", "test", "wrong", "right") if draft.get(k)}
    if rid:
        if rid not in rules: return [], rid, [("write", "There is no rule %s to edit." % rid, [])]
        cur = read.get_rule(rid, root)
        for k, new in fields.items():
            if (draft.get(k) or "").strip() == (cur.get(k) or "").strip(): continue   # the plain words came back unchanged
            src = (cur.get("source") or {}).get(k)
            if src is None: return [], rid, [("write", "The source of %s cannot be read, so it cannot be edited." % rid, [])]
            edits.append({"op": "replace", "rule": rid, "addr": "%s.head" % k, "find": src, "with": new, "origin": origin})
        if draft.get("title") and draft["title"].strip() != cur["title"]: edits.append({"op": "title", "rule": rid, "title": draft["title"].strip()})
        if not [e for e in edits if e["op"] != "value"] and not problems: problems.append(("write", "The draft changes nothing in %s." % rid, []))
        return edits, rid, problems
    sub = draft.get("subject"); inside = [r for r in rules.values() if r["subject"] == sub]
    if not inside: return [], None, problems + [("write", "There is no subject %r. Pick one of the rule files." % sub, [])]
    for k in ("title", "rule", "test", "wrong", "right"):
        if not (draft.get(k) or "").strip(): return [], None, problems + [("write", "A new rule needs its %s." % {"rule": "rule sentence", "test": "test"}.get(k, k), [])]
    last = inside[-1]["id"]; pre = last.rsplit("-", 1)[0]
    nxt = max(int(r.rsplit("-", 1)[1]) for r in rules if r.rsplit("-", 1)[0] == pre) + 1; rid = "%s-%d" % (pre, nxt)
    rule_text = fields["rule"] + "".join(" See {{ref %s}}." % r for r in refs if "{{ref %s}}" % r not in fields["rule"])
    w = int(draft.get("weight") or 2)
    secs = [{"kind": "rule", "head": " " + rule_text},
            {"kind": "grounding", "head": " Derived: no book states it; added by %s on %s.%s `[derived]`" % (author, today, " Needs the running page." if draft.get("seen") == "running" else "")},
            {"kind": "test", "head": " " + fields["test"]}, {"kind": "wrong", "head": " " + fields["wrong"]}, {"kind": "right", "head": " " + fields["right"]},
            {"kind": "crop", "head": " none."},
            {"kind": "score", "lines": [[0, "0 — ✗:", "the wrong example applies and the objective test fails `[derived]`"], [5, "5 — THRESHOLD:", "the objective test holds `[derived]`"], [10, "10 — ✓", "+ the right example is met in full `[derived]`"]]},
            {"kind": "weight", "head": " %s (%d): set by %s." % (WORDS.get(w, "medium"), w, author)}]
    edits.append({"op": "add-rule", "file": _camel(sub), "after": last, "id": rid, "title": draft["title"].strip(), "origin": origin, "sections": secs})
    return edits, rid, problems


def _plain_fault(f, rid):
    m = re.match(r"edit \d+ \((\w[\w-]*) ([^)]*)\): (.*)", f); what = m.group(3) if m else f
    who = rid or "The new rule"
    if "loose number" in what:
        d = re.search(r"'(.*)'", what)
        return "numbers", "A sentence of %s holds a number as plain words (%s). A number in a rule is a named value with a unit: add it to the numbers of the draft and write {name} where it stands." % (who, d.group(1).strip() if d else "..."), []
    if "reference to a rule that does not exist" in what:
        x = what.split(":")[-1].strip().replace("_", "-"); return "references", "%s points to %s, and no rule has that id." % (who, x), [x]
    if "citation of a value that does not exist" in what:
        x = what.split(":")[-1].strip(); return "numbers", "%s uses the number %s, which is not defined." % (who, x), []
    if "exists" in what or "already" in what: return "numbers", "A number or an id of the draft exists already: %s" % what, []
    return "write", "The draft cannot be written as a rule: %s" % what, []


def _set_title(lean, rid, title):
    name = rid.replace("-", "_")
    for p in glob.glob(os.path.join(lean, "DesignRules", "Lib", "*.lean")):
        t = open(p, encoding="utf-8").read()
        m = re.search(r"(?m)^def %s : Rule := \{\n  id := [^\n]*\n  title := \"((?:[^\"\\]|\\.)*)\"" % re.escape(name), t)
        if m:
            open(p, "w", encoding="utf-8").write(t[:m.start(1) - 1] + json.dumps(title, ensure_ascii=False) + t[m.end(1) + 1:]); return True
    return False


def _update_checks(lean):
    ids = open(os.path.join(lean, "DesignRules", "Ids.lean"), encoding="utf-8").read(); a = ids.index("def RuleId.all")
    n = len(re.findall(r"\.[A-Z0-9_]+", ids[a + 30:ids.index("\n]", a)])); refs = 0
    for p in glob.glob(os.path.join(lean, "DesignRules", "Lib", "*.lean")):
        t = open(p, encoding="utf-8").read()
        for m in re.finditer(r"(?m)^def [A-Z0-9_]+ : Rule := \{\n", t): refs += len(re.findall(r"\.ref \.[A-Z0-9_]+", t[m.end():t.index("\n}\n", m.end())]))
    p = os.path.join(lean, "DesignRules", "Checks.lean"); t = open(p, encoding="utf-8").read()
    t = re.sub(r"(theorem rule_count : allRules\.length = )\d+", r"\g<1>%d" % n, t)
    t = re.sub(r"(theorem reference_count : .*? = )\d+( :=)", r"\g<1>%d\2" % refs, t)
    open(p, "w", encoding="utf-8").write(t)


def refresh_cited(lean):
    """Checks.lean holds the list of the values that the rules cite, written out (the kernel does not share a closed term, so it computes the list once and not once for each value).
    Rewritten from the rules after every change. A library whose Checks.lean has no such list is left as it is."""
    p = os.path.join(lean, "DesignRules", "Checks.lean"); t = open(p, encoding="utf-8").read()
    if "def citedList : List ValueId := [" not in t: return True
    probe = os.path.join(lean, "CitedProbe.lean")
    open(probe, "w", encoding="utf-8").write("import DesignRules.All\nimport DesignRules.Facts\nnamespace DesignRules\ndef citedNow (rs : List Rule) : List ValueId := (rs.map fun r => r.cites.map (·.1)).flatten\n"
                                              "#eval (citedNow allRules).map fun v => ValueId.all.findIdx (· == v)\nend DesignRules\n")
    try: r = _run(["lake", "env", "lean", "CitedProbe.lean"], lean)
    finally:
        try: os.remove(probe)
        except OSError: pass
    if r.returncode: return False
    vt = open(os.path.join(lean, "DesignRules", "Values.lean"), encoding="utf-8").read(); a = vt.index("def ValueId.all : List ValueId := [")
    order = re.findall(r"\.(\w+)", vt[a + 34:vt.index("\n]", a)])
    items = [".%s" % order[int(i)] for i in re.findall(r"\d+", r.stdout)]; lines = []; cur = "  "
    for it in items:
        if len(cur) + len(it) + 2 > 110: lines.append(cur.rstrip()); cur = "  "
        cur += it + ", "
    lines.append(cur.rstrip()); body = "\n".join(lines).rstrip().rstrip(",")
    t = re.sub(r"(def citedList : List ValueId := \[\n).*?(\n\]\n)", lambda m: m.group(1) + body + m.group(2), t, flags=re.S)
    open(p, "w", encoding="utf-8").write(t); return True


def _checks_text(lean):
    """The text of the files that hold the definitions of the proof: Checks.lean, and ValueChecks.lean when the library has it"""
    t = open(os.path.join(lean, "DesignRules", "Checks.lean"), encoding="utf-8").read(); p = os.path.join(lean, "DesignRules", "ValueChecks.lean")
    return t + ("\n\n" + open(p, encoding="utf-8").read() if os.path.exists(p) else "")


# ---------- the contradictions: the definitions of Checks.lean, run on the values
def _conflicts(lean):
    """The pairs of values that the proof calls a conflict: the definitions of DesignRules/Checks.lean, copied word for word and run on ValueId.all."""
    t = _checks_text(lean); defs = []
    for name in ("overlap", "rootIn", "root", "apart", "linked", "isSet", "clash", "clashesWith", "conflicts"):
        m = re.search(r"(?ms)^def %s\b.*?(?=\n\n|\Z)" % name, t)
        if not m: return None, "The definition %s was not found in Checks.lean." % name
        defs.append(m.group(0))
    src = ("import DesignRules.Values\nimport DesignRules.Facts\n\nnamespace DesignRules\n\n" + "\n\n".join(defs) +
           "\n\n#eval (conflicts ValueId.all).map fun (a, b) => (ValueId.all.findIdx (· == a), ValueId.all.findIdx (· == b))\n\nend DesignRules\n")
    p = os.path.join(lean, "Probe.lean"); open(p, "w", encoding="utf-8").write(src)
    r = _run(["lake", "env", "lean", "Probe.lean"], lean)
    if r.returncode: return None, r.stdout + r.stderr
    pairs = re.findall(r"\((\d+), (\d+)\)", r.stdout)
    vt = open(os.path.join(lean, "DesignRules", "Values.lean"), encoding="utf-8").read(); a = vt.index("def ValueId.all : List ValueId := [")
    order = re.findall(r"\.(\w+)", vt[a + 34:vt.index("\n]", a)])
    return [(order[int(x)], order[int(y)]) for x, y in pairs], ""


def _value_info(lean, vid):
    vt = open(os.path.join(lean, "DesignRules", "Values.lean"), encoding="utf-8").read()
    m = re.search(r"(?m)^  \| \.%s => \{ q := \.(\w+), scope := \.(\w+), rel := \.(\w+), forms := (\[.*?\]\]|\[\]), unit := \"((?:[^\"\\]|\\.)*)\"" % re.escape(vid), vt)
    users = []
    for p in sorted(glob.glob(os.path.join(lean, "DesignRules", "Lib", "*.lean"))):
        t = open(p, encoding="utf-8").read()
        for rm in re.finditer(r"(?m)^def ([A-Z0-9]+_\d+) : Rule := \{\n", t):
            if ".val .%s " % vid in t[rm.end():t.index("\n}\n", rm.end())]: users.append(rm.group(1).replace("_", "-"))
    return {"q": m.group(1), "scope": m.group(2), "rel": m.group(3), "forms": json.loads(m.group(4)), "unit": m.group(5), "rules": users}


def _words(q): return re.sub(r"([A-Z])", lambda m: " " + m.group(1).lower(), q)


def _say(v, unit=""):
    f = " to ".join(str(x) for x in v["forms"][0]) if v["forms"] else ""
    pre = {"atLeast": "at least ", "atMost": "at most ", "exactly": "exactly ", "under": "under ", "about": "about "}.get(v["rel"], "")
    u = v["unit"] or unit
    return "%s%s%s" % (pre, f, (" " + u) if u else "")


def _conflict_cards(lean, pairs, new_values, draft_rule):
    cards = []
    for a, b in pairs:
        va, vb = _value_info(lean, a), _value_info(lean, b)
        mine = a if a in new_values else b if b in new_values else a
        vm, vo = (va, vb) if mine == a else (vb, va)
        mine_rule = draft_rule if mine in new_values else (vm["rules"][0] if vm["rules"] else "?")
        others = vo["rules"] or ["?"]
        scope = SCOPE_WORDS.get(vm["scope"] if vm["scope"] != "any" else vo["scope"], "any screen")
        cards.append({"rule": mine_rule, "with": others[0], "also": others[1:],
                      "why": "This says %s; %s says %s. Both set the %s on %s, so both cannot hold." % (_say(vm, vo["unit"]), others[0], _say(vo, vm["unit"]), _words(vm["q"]), scope)})
    return cards


# ---------- the check
def check(draft, emit=lambda ev: None, *, root=None, author=None):
    """Writes the draft into a copy of lean/, builds the proof there and reports each step. Nothing in the real source changes."""
    proof, ctx = _check(draft, emit, read.repo(root), author, False)
    return proof


def _as_list(draft):
    """one draft, a list of drafts, or {"drafts": [...]}: the list of drafts. All of them are written in one copy and proved once: all or none."""
    if isinstance(draft, list): return draft
    if isinstance(draft, dict) and isinstance(draft.get("drafts"), list): return draft["drafts"]
    return [draft]


def _check(draft, emit, root, author, keep, until=None):
    drafts = _as_list(draft); draft = drafts[0] if drafts else {}
    t0 = time.time(); proof = {"ok": True, "seconds": 0.0, "steps": [], "conflicts": [], "rules": [], "log": ""}; S = Step(emit, proof)
    author = author or draft.get("author") or "a person using the studio"; today = datetime.date.today().isoformat()
    tmp = tempfile.mkdtemp(prefix="rulesvc-"); ctx = {"tmp": tmp, "rule": None}

    def done():
        proof["seconds"] = round(time.time() - t0, 1)
        if ctx.get("stop_proof"): ctx["stop_proof"]()      # never leave the long build running after a check that ended early
        if not keep: _drop(tmp)
        return proof, ctx
    try:
        S.run("write", "Writing your draft as Lean source in a copy of the library.")
        os.environ["PATH"] = os.path.expanduser("~/.elan/bin") + os.pathsep + os.environ.get("PATH", "")
        if shutil.which("lake") is None:
            S.fail("write", "Lean is not installed on this machine, so a rule cannot be checked. Reading rules still works."); return done()
        rules, _ = read._load(root)
        edits = []; problems = []; ids = []; seen = dict(rules)
        for d in drafts:
            e, r_, pr = build_edits(d, seen, root, author, today); edits += e; problems += pr
            if r_:
                ids.append(r_); seen.setdefault(r_, {"id": r_, "subject": d.get("subject"), "title": d.get("title", "")})
        rid = ids[0] if ids else None; ctx["rule"] = rid; ctx["rules"] = ids; proof["rules"] = ids
        for step, text, w in problems:
            if step == "write": S.fail("write", text, w); return done()
        S.ok("write", "Your draft is written as the source of %s." % (rid or "a new rule"), [rid] if rid else [])
        if problems:
            step, text, w = sorted(problems, key=lambda p: ("numbers", "references").index(p[0]))[0]
            if step == "references": S.run("numbers", "Checking that every number has a unit."); S.ok("numbers", "Every number has a unit.")
            S.run(step, "Checking the %s." % ("numbers" if step == "numbers" else "links to other rules")); S.fail(step, text, w); return done()
        copy = os.path.join(tmp, "root"); os.makedirs(copy); lean = os.path.join(copy, "lean"); _clone(os.path.join(root, "lean"), lean)
        for d in ("rules", "tools"):
            if os.path.exists(os.path.join(root, d)): _clone(os.path.join(root, d), os.path.join(copy, d))
        ctx["copy"] = copy
        titles = [e for e in edits if e["op"] == "title"]; edits = [e for e in edits if e["op"] != "title"]
        if edits:
            ef = os.path.join(tmp, "edits.json"); json.dump(edits, open(ef, "w", encoding="utf-8"), ensure_ascii=False)
            r = _run([sys.executable, "-I", "tools/edit_rule.py", "apply", ef], lean); out = r.stdout + r.stderr
            faults = [l[7:] for l in out.splitlines() if l.startswith("FAULT: ")]
            if r.returncode or faults:
                cls = [_plain_fault(f, rid) for f in faults] or [("write", "The draft cannot be written as source.", [])]
                for want in ("write", "numbers", "references"):
                    hit = [c for c in cls if c[0] == want]
                    if hit:
                        if want == "references": S.run("numbers", "Checking that every number has a unit."); S.ok("numbers", "Every number has a unit.")
                        if want != "write": S.run(want, "Checking the %s." % ("numbers" if want == "numbers" else "links to other rules"))
                        S.fail(want, hit[0][1], hit[0][2], log=out); return done()
        for t in titles: _set_title(lean, t["rule"], t["title"])
        _update_checks(lean)
        S.run("numbers", "Checking that every number is typed, with its unit, and compiling the rules.")
        r = _run(["lake", "build", "DesignRules.All", "DesignRules.Facts", "DesignRules.Values"], lean); out = r.stdout + r.stderr   # everything that the generator and the quick check import
        if r.returncode:
            if re.search(r"unknown (constant|identifier)", out): S.fail("references", "A rule points to something that does not exist. See the log.", log=out)
            else: S.fail("numbers", "The rules do not compile. See the log.", log=out)
            return done()
        if not refresh_cited(lean): S.fail("numbers", "The list of cited values could not be written. See the log."); return done()
        # the whole proof (the Checks file) starts now, beside the quick steps: it is the long part, and the steps below do not need its answer
        proof_log = os.path.join(tmp, "proof.log"); proof_out = open(proof_log, "w"); ctx["proof_proc"] = subprocess.Popen(["lake", "build"], cwd=lean, stdout=proof_out, stderr=subprocess.STDOUT, text=True)
        def stop_proof():
            p_ = ctx.get("proof_proc")
            if p_ and p_.poll() is None: p_.terminate(); p_.wait()
        ctx["stop_proof"] = stop_proof
        r = _run(["lake", "env", "lean", "--run", "Main.lean", os.path.join(copy, "rules")], lean); out = r.stdout + r.stderr
        if r.returncode:
            stop_proof(); loose = re.findall(r"^\s+([A-Z0-9]+-\d+): (.*)$", out, flags=re.M)
            if loose:
                ids = sorted({a for a, _ in loose}); first_ = loose[0]
                S.fail("numbers", "In %s, the text still says %s as plain words. Make it a named number with a unit." % (first_[0], first_[1].strip()[:60]), ids, log=out)
            else:
                S.fail("numbers", "The rule files could not be written from the source. See the log.", log=out)
            return done()
        generated = out
        S.ok("numbers", "Every number is typed and has its unit.")
        S.run("references", "Checking that every link points to a rule that exists.")
        S.ok("references", "Every link points to a rule that exists.")
        S.run("contradictions", "Checking that no two rules give different numbers for the same thing.")
        pairs, err = _conflicts(lean)
        if pairs is None: stop_proof(); S.fail("contradictions", "The check for contradictions could not run. See the log.", log=err); return done()
        if pairs:
            stop_proof(); cards = _conflict_cards(lean, pairs, {e["id"] for e in edits if e["op"] in ("value", "set-value")}, rid)
            S.fail("contradictions", cards[0]["why"], [cards[0]["with"]] + cards[0]["also"], conflicts=cards); return done()
        S.ok("contradictions", "No two rules contradict each other.")
        if until == "contradictions": stop_proof(); return done()     # for tests: everything but the whole proof
        S.run("build", "Running the whole Lean proof. This takes a few minutes.")
        ctx["proof_proc"].wait(); proof_out.close(); out = open(proof_log, encoding="utf-8", errors="replace").read()
        if ctx["proof_proc"].returncode:
            th = [k for k in LEAN_FAIL if k in out]
            S.fail("build", LEAN_FAIL[th[0]] if th else "The Lean proof does not pass. See the log.", log=out); return done()
        proof["log"] = _tail(generated)
        S.ok("build", "The Lean proof passes: the rules are consistent.")
        return done()
    except Exception as e:
        S.fail("write", "The check stopped on an unexpected error: %s" % e, log=repr(e)); return done()


# ---------- the save
def _changed(src, dst, rel_dirs):
    """files of dst that differ from src or are new: relative paths"""
    out = []
    for d in rel_dirs:
        for dp, dn, fs in os.walk(os.path.join(dst, d)):
            dn[:] = [x for x in dn if x != ".lake"]
            for f in fs:
                a = os.path.join(dp, f); rel = os.path.relpath(a, dst); b = os.path.join(src, rel)
                if not os.path.exists(b) or open(a, "rb").read() != open(b, "rb").read(): out.append(rel)
    return sorted(out)


def save(draft, emit=lambda ev: None, *, root=None, author=None):
    """The same check, and only on a pass: writes the real source, rules/*.md, the digest and app/data. Commits nothing."""
    root = read.repo(root)
    with writer_lock(root):
        proof, ctx = _check(draft, emit, root, author, True)
        try:
            if not proof["ok"]: return {"saved": False, "proof": proof, "rule": None}
            copy = ctx["copy"]; files = _changed(root, copy, ["lean/DesignRules", "rules"]); old = {}
            try:
                for rel in files:
                    dst = os.path.join(root, rel); old[rel] = open(dst, "rb").read() if os.path.exists(dst) else None
                    os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile(os.path.join(copy, rel), dst)
                for script in (["tools/digest.py"], ["app/scripts/rules_data.py", "app"], ["app/scripts/pending_rules.py"]):
                    if os.path.exists(os.path.join(root, script[0])):
                        r = _run([sys.executable, "-I"] + script, root)
                        if r.returncode: raise RuntimeError("%s: %s" % (script[0], (r.stdout + r.stderr)[-300:]))
            except Exception as e:
                for rel, b in old.items():
                    dst = os.path.join(root, rel)
                    if b is None:
                        if os.path.exists(dst): os.remove(dst)
                    else: open(dst, "wb").write(b)
                proof["ok"] = False
                proof["steps"].append({"step": "build", "state": "fail", "text": "The proof passed but the files could not be written, so nothing was saved: %s" % e, "with": []}); proof["log"] = str(e)
                return {"saved": False, "proof": proof, "rule": None}
            try:   # the next check starts from the build that just passed
                real = os.path.join(root, "lean", ".lake", "build"); new = os.path.join(copy, "lean", ".lake", "build"); aside = real + ".old-%d" % os.getpid()
                if os.path.isdir(new):
                    if os.path.exists(real): os.rename(real, aside)
                    _clone(new, real); _drop(aside)
            except Exception: pass
            return {"saved": True, "proof": proof, "rule": read.get_rule(ctx["rule"], root), "rules": [read.get_rule(i, root) for i in ctx["rules"]], "files": files}
        finally:
            _drop(ctx["tmp"])
