"""Reads the rules from the generated files (rules/*.md and app/scenes). No Lean is needed."""
import glob, json, os, re, subprocess, sys

SKIP = {"DIGEST.md", "DESIGN-PRINCIPLES.md", "COMPLETENESS.md", "CROPS.md", "machine-made-marks.md"}
WORDS = {1: "low", 2: "medium", 3: "high"}


def repo(root=None):
    """The repository folder: the argument, else $RULESVC_REPO, else the folder above studio/."""
    return os.path.abspath(root or os.environ.get("RULESVC_REPO") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def _field(body, label):
    m = re.search(r"^\*\*" + re.escape(label) + r"\.?\*\*\.?\s*(.*?)(?=^\*\*[^\n]{1,60}\*\*|\Z)", body, flags=re.M | re.S)
    return m.group(1).strip() if m else ""


def _animated(root):
    text = ""
    for f in glob.glob(os.path.join(root, "app", "scenes", "*.js")):
        with open(f, encoding="utf-8") as h: text += h.read() + "\n"
    return set(re.findall(r"\b[A-Z][A-Z0-9]*-\d+\b", text))


_CACHE = {}


def _stamp(root, *patterns):
    return tuple((f, os.stat(f).st_mtime_ns) for pat in patterns for f in sorted(glob.glob(os.path.join(root, pat))))


def _load(root):
    """The rules, parsed once for as long as rules/*.md and app/scenes stay the same"""
    key = ("rules", root); stamp = _stamp(root, "rules/*.md", "app/scenes/*.js")
    if _CACHE.get(key, (None,))[0] != stamp: _CACHE[key] = (stamp, _load_now(root))
    return _CACHE[key][1]


def _load_now(root):
    out = {}; anim = _animated(root); order = []
    for f in sorted(glob.glob(os.path.join(root, "rules", "*.md"))):
        name = os.path.basename(f)
        if name in SKIP: continue
        with open(f, encoding="utf-8") as h: t = h.read()
        blocks = list(re.finditer(r"^### ([A-Z0-9]+-\d+) — (.*?)\n(.*?)(?=^### |\Z)", t, flags=re.M | re.S))
        if not blocks: continue
        stem = name[:-3]; sub_name = (re.match(r"# (.*)", t) or [None, stem])[1].strip()
        for m in blocks:
            rid, title, body = m.group(1), m.group(2).strip(), m.group(3)
            w = re.search(r"\((\d)\)", _field(body, "Weight")); weight = int(w.group(1)) if w else None
            rule = _field(body, "Rule")
            thr = re.search(r"THRESHOLD:?\*\*:?\s*(.+)", body); limit = re.sub(r"\s*`\[derived.*", "", re.sub(r"\s*\*\(source:.*", "", thr.group(1).strip())) if thr else ""
            sents = re.split(r"(?<=[.;])\s", rule) if rule else []
            out[rid] = {"id": rid, "title": title, "subject": stem, "subject_name": sub_name, "weight": weight,
                        "sentence": sents[0] if sents else "", "rule": " ".join(sents[:2]), "limit": limit, "refs": [], "_body": body,
                        "wrong": _field(body, "✗ WRONG"), "right": _field(body, "✓ RIGHT"), "test": _field(body, "Objective test"),
                        "has_animation": rid in anim, "grounding": _field(body, "Grounding"), "crop": _field(body, "Crop"),
                        "score": _field(body, "Score — grounded ladder (0→10)") or _field(body, "Score (0–10)"), "full": ("### %s — %s\n" % (rid, title)) + body.strip()}
            order.append(rid)
    for rid in order:
        seen = []
        for x in re.findall(r"\b[A-Z][A-Z0-9]*-\d+\b", out[rid].pop("_body")):
            if x != rid and x in out and x not in seen: seen.append(x)
        out[rid]["refs"] = seen
    return out, order


CARD = ("id", "title", "subject", "subject_name", "weight", "sentence", "rule", "limit", "refs", "wrong", "right", "test", "has_animation")


def list_rules(root=None):
    """The RuleCard of every rule, in the order of the rule files."""
    rules, order = _load(repo(root))
    return [{k: rules[i][k] for k in CARD} for i in order]


def subjects(root=None):
    """The rule files as subjects: [{id, name, count}]"""
    rules, order = _load(repo(root)); out = {}
    for i in order:
        r = rules[i]; s = out.setdefault(r["subject"], {"id": r["subject"], "name": r["subject_name"], "count": 0}); s["count"] += 1
    return list(out.values())


def _source(root, rid):
    """The words of the rule with their marks, as the Lean source holds them (for editing); {} when Lean tools are missing."""
    lean = os.path.join(root, "lean")
    if not os.path.exists(os.path.join(lean, "tools", "edit_rule.py")): return {}
    r = subprocess.run([sys.executable, "-I", "tools/edit_rule.py", "show", rid], cwd=lean, capture_output=True, text=True)
    if r.returncode: return {}
    out = {}
    for m in re.finditer(r"\n\[(rule|test|wrong|right)\.head\]\n(.*?)(?=\n\n\[|\Z)", r.stdout, flags=re.S): out[m.group(1)] = m.group(2).strip()
    return out


OPS = {"atLeast": "≥", "atMost": "≤", "exactly": "=", "between": "range", "about": "≈", "under": "<", "oneOf": "oneOf", "never": "never"}


def _values(root, rid):
    """The typed values that the rule cites in the Lean source: [{id, op, n, forms, unit, quantity, scope}]"""
    lean = os.path.join(root, "lean", "DesignRules")
    try:
        name = rid.replace("-", "_"); ids = []
        for p in glob.glob(os.path.join(lean, "Lib", "*.lean")):
            with open(p, encoding="utf-8") as h: t = h.read()
            m = re.search(r"(?m)^def %s : Rule := \{\n" % re.escape(name), t)
            if m:
                for v in re.findall(r"\.val \.(\w+) \d+", t[m.end():t.index("\n}\n", m.end())]):
                    if v not in ids: ids.append(v)
                break
        with open(os.path.join(lean, "Values.lean"), encoding="utf-8") as h: vt = h.read()
    except (OSError, ValueError): return []
    out = []
    for v in ids:
        m = re.search(r"(?m)^  \| \.%s => \{ q := \.(\w+), scope := \.(\w+), rel := \.(\w+), forms := (\[.*?\]\]|\[\]), unit := \"((?:[^\"\\]|\\.)*)\"" % re.escape(v), vt)
        if not m: continue
        forms = json.loads(m.group(4))
        out.append({"id": v, "op": OPS.get(m.group(3), m.group(3)), "n": forms[0] if forms else [], "forms": forms, "unit": m.group(5), "quantity": m.group(1), "scope": m.group(2)})
    return out


def values(root=None):
    """Every typed value of the library, from Values.lean: {id: {id, q, scope, rel, op, forms, unit, what, refines, rules}}; parsed once while the Lean files stay the same"""
    root = repo(root); key = ("values", root); stamp = _stamp(root, "lean/DesignRules/Values.lean", "lean/DesignRules/Lib/*.lean")
    if _CACHE.get(key, (None,))[0] != stamp: _CACHE[key] = (stamp, _values_now(root))
    return _CACHE[key][1]


def _values_now(root):
    lean = os.path.join(root, "lean", "DesignRules")
    with open(os.path.join(lean, "Values.lean"), encoding="utf-8") as h: vt = h.read()
    out = {}
    for m in re.finditer(r'(?m)^  \| \.(\w+) => \{ q := \.(\w+), scope := \.(\w+), rel := \.(\w+), forms := (\[.*?\]\]|\[\]), unit := "((?:[^"\\]|\\.)*)", what := "((?:[^"\\]|\\.)*)"(.*) \}$', vt):
        rf = re.search(r"refines := some \.(\w+)", m.group(8))
        out[m.group(1)] = {"id": m.group(1), "q": m.group(2), "scope": m.group(3), "rel": m.group(4), "op": OPS.get(m.group(4), m.group(4)), "forms": json.loads(m.group(5)),
                           "unit": m.group(6), "what": m.group(7).replace('\\"', '"'), "refines": rf.group(1) if rf else None, "rules": [],
                           "role": "target" if "role := .target" in m.group(8) else "norm"}
    for p in glob.glob(os.path.join(lean, "Lib", "*.lean")):
        with open(p, encoding="utf-8") as h: t = h.read()
        for rm in re.finditer(r"(?m)^def ([A-Z0-9]+_\d+) : Rule := \{\n", t):
            for v in set(re.findall(r"\.val \.(\w+) \d+", t[rm.end():t.index("\n}\n", rm.end())])):
                if v in out: out[v]["rules"].append(rm.group(1).replace("_", "-"))
    return out


def names():
    """{value id: {name, says}}: the plain name of each variable, from rulesvc/names/*.json; read again when a file changes"""
    here = os.path.dirname(os.path.abspath(__file__)); stamp = _stamp(here, "names/*.json")
    if _CACHE.get("names", (None,))[0] != stamp:
        out = {}
        for f, _ in stamp:
            try:
                with open(f, encoding="utf-8") as h: out.update(json.load(h))
            except (OSError, ValueError): pass   # a file that is being written: the next read has it
        _CACHE["names"] = (stamp, out)
    return _CACHE["names"][1]


def _named(root, rows):
    """Each value with its plain name, what it stands for, and every rule that uses it"""
    try: known = values(root)
    except (OSError, ValueError): known = {}
    plain = names()
    return [{**v, "what": known.get(v["id"], {}).get("what", ""), "rules": sorted(known.get(v["id"], {}).get("rules", [])), **plain.get(v["id"], {})} for v in rows]


def _marks(root):
    """{value id: its first citation in the sentences of the rules, as `edit_rule.py show` prints it}: the exact form (a decimal, a ratio, a range) is in the words, not in the value.
    Lean writes  .val .<id> 0 [.sep "> ~", .num 0, .sep ".", .num 1]"""
    out = {}; item = r'\.sep "((?:[^"\\]|\\.)*)"|\.num (\d+)'
    for p in sorted(glob.glob(os.path.join(root, "lean", "DesignRules", "Lib", "*.lean"))):
        with open(p, encoding="utf-8") as h: t = h.read()
        for m in re.finditer(r'\.val \.(\w+) 0 \[((?:\s*(?:\.sep "(?:[^"\\]|\\.)*"|\.num \d+)\s*,?)*)\]', t):
            if m.group(1) in out: continue
            tpl = "".join(("⟨%s⟩" % k) if k else sep.replace('\\"', '"').replace("\\\\", "\\") for sep, k in re.findall(item, m.group(2)))
            out[m.group(1)] = "{{val %s 0 | %s}}" % (m.group(1), tpl)
    return out


def variables(root=None):
    """Every variable of the library for the list a person types into: [{id, name, says, op, n, unit, quantity, scope, rules, mark}].
    `mark` is the reference as the Lean source writes it, with the figures as slots."""
    root = repo(root); plain = names(); cited = _marks(root); out = []
    for v in values(root).values():
        n = v["forms"][0] if v["forms"] else []
        slots = (" to " if v["rel"] == "between" else "/" if v["rel"] in ("oneOf", "never") else " ").join("⟨%d⟩" % i for i in range(len(n)))
        sign = {"atLeast": "≥", "atMost": "≤", "under": "<", "about": "~"}.get(v["rel"], "")
        out.append({"id": v["id"], "name": plain.get(v["id"], {}).get("name") or v["what"], "says": plain.get(v["id"], {}).get("says") or v["what"], "what": v["what"],
                    "op": v["op"], "n": n, "forms": v["forms"], "unit": v["unit"], "quantity": v["q"], "scope": v["scope"], "rules": sorted(v["rules"]),
                    "mark": cited.get(v["id"]) or "{{val %s 0 | %s%s%s}}" % (v["id"], sign, slots, v["unit"])})
    return sorted(out, key=lambda v: v["name"].lower())


def get_rule(rid, root=None):
    """One rule: the card, the whole text, and the source words with marks that a draft can edit."""
    root = repo(root); rules, _ = _load(root)
    if rid not in rules: raise KeyError("There is no rule %s." % rid)
    r = dict(rules[rid]); r["source"] = _source(root, rid); r["source"]["values"] = _named(root, _values(root, rid)); return r


def quantities(root=None):
    """The things that a value can measure (the names of Lean's Quantity), for the list a person picks from."""
    p = os.path.join(repo(root), "lean", "DesignRules", "Values.lean")
    with open(p, encoding="utf-8") as h: t = h.read()
    a = t.index("inductive Quantity where"); b = t.index("deriving", a)
    return re.findall(r"\b([a-z][A-Za-z0-9]*)\b", t[a + 24:b])
