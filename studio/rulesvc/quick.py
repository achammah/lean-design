"""The quick clash check: the definitions of lean/DesignRules/Checks.lean, run on a few new values against every value of the library, with no full build.
`clash` of the proof is copied word for word and changed in two places only: the first value is a Value record (a draft value that has no constructor yet)
and `linked` reads its `refines`. The proof of the whole library (`lake build`) stays the last word; this is the fast look."""
import hashlib, json, os, re, shutil, subprocess, tempfile, threading

from . import read

_LOCK = threading.Lock()
SCOPES = ("any", "appScreen", "page", "phone")
REL = {"≥": "atLeast", "≤": "atMost", "=": "exactly", "range": "between", "<": "under", "≈": "about", "oneOf": "oneOf", "never": "never"}
PLAIN = {"atLeast": "≥", "atMost": "≤", "exactly": "=", "between": "range", "under": "<", "about": "≈", "oneOf": "oneOf", "never": "never"}


def _fingerprint(lean):
    h = hashlib.sha1()
    for dp, dn, fs in os.walk(os.path.join(lean, "DesignRules")):
        for f in sorted(fs):
            p = os.path.join(dp, f); st = os.stat(p); h.update(("%s|%d|%d" % (p, st.st_size, int(st.st_mtime))).encode())
    return h.hexdigest()[:16]


def warm_lean(root):
    """A copy of lean/ with its build, kept between calls: the second call starts at once. It is made again when the source changed."""
    lean = os.path.join(read.repo(root), "lean")
    if not os.path.isdir(os.path.join(lean, ".lake", "build")): raise RuntimeError("The Lean library is not built yet. Run `lake build` in %s once; the checks start after it." % lean)
    fp = _fingerprint(lean)
    base = os.path.join(tempfile.gettempdir(), "rulesvc-warm-%s" % hashlib.sha1(lean.encode()).hexdigest()[:10]); dst = os.path.join(base, "lean"); mark = os.path.join(base, "fingerprint")
    with _LOCK:
        if os.path.exists(mark) and open(mark).read() == fp and os.path.isdir(os.path.join(dst, ".lake", "build")): return dst   # a copy with no build is no copy
        shutil.rmtree(base, ignore_errors=True); os.makedirs(base)
        r = subprocess.run(["cp", "-cR", lean, dst], capture_output=True, text=True)
        if r.returncode: shutil.copytree(lean, dst, symlinks=True)
        open(mark, "w").write(fp); return dst


def _defs(lean):
    t = open(os.path.join(lean, "DesignRules", "Checks.lean"), encoding="utf-8").read(); out = {}
    vc = os.path.join(lean, "DesignRules", "ValueChecks.lean")
    if os.path.exists(vc): t += "\n\n" + open(vc, encoding="utf-8").read()      # the clash definitions moved there
    for name in ("overlap", "rootIn", "root", "isSet", "clash"):
        m = re.search(r"(?ms)^def %s\b.*?(?=\n\n|\Z)" % name, t)
        if not m: raise RuntimeError("The definition %s is not in Checks.lean." % name)
        out[name] = m.group(0)
    clash = out["clash"]
    for need in ("def clash (a b : ValueId)", "a.get.", "!linked a b"):
        if need not in clash: raise RuntimeError("The definition of clash in Checks.lean has changed; the quick check must follow it.")
    out["clash"] = clash.replace("def clash (a b : ValueId)", "def clashV (a : Value) (b : ValueId)").replace("a.get.", "a.").replace("!linked a b", "!linkedV a b")
    return out


def _lit(v):
    q = v["q"]; sc = v.get("scope") or "any"
    if sc not in SCOPES: sc = "any"
    forms = "[%s]" % ", ".join("[%s]" % ", ".join(str(int(x)) for x in f) for f in v["forms"])
    ref = ("some .%s" % v["refines"]) if v.get("refines") else "none"
    return '{ q := .%s, scope := .%s, rel := .%s, forms := %s, unit := "%s", what := "", role := .norm, refines := %s }' % (q, sc, v["rel"], forms, v.get("unit", "").replace('"', ""), ref)


def clashes(root, extras):
    """extras: [{q, scope, rel (atLeast|... or a sign), forms, unit, refines (value id or None), exclude: [value ids that are replaced]}].
    Returns [[value id that clashes, ...]] for each extra, from the proof's own definition of a clash."""
    if not extras: return []
    lean = warm_lean(root); d = _defs(lean)
    extras = [dict(e, rel=REL.get(e["rel"], e["rel"])) for e in extras]
    rows = ",\n  ".join("(%s, [%s])" % (_lit(e), ", ".join(".%s" % x for x in e.get("exclude") or [])) for e in extras)
    src = ("import DesignRules.Values\nimport DesignRules.Facts\n\nnamespace DesignRules\n\n%s\n\n%s\n\n%s\n\n%s\n\n"
           "def linkedV (a : Value) (b : ValueId) : Bool := match a.refines with | some p => root p == root b | none => false\n\n%s\n\n"
           "def extras : List (Value × List ValueId) := [\n  %s\n]\n\n"
           "#eval extras.map fun (e, ex) => (ValueId.all.filter fun v => !(ex.contains v) && clashV e v).map fun v => ValueId.all.findIdx (· == v)\n\nend DesignRules\n"
           % (d["overlap"], d["rootIn"], d["root"], d["isSet"], d["clash"], rows))
    p = os.path.join(lean, "Quick-%d.lean" % threading.get_ident()); open(p, "w", encoding="utf-8").write(src)
    try:
        env = dict(os.environ); env["PATH"] = os.path.expanduser("~/.elan/bin") + os.pathsep + env.get("PATH", "")
        r = subprocess.run(["lake", "env", "lean", os.path.basename(p)], cwd=lean, capture_output=True, text=True, env=env)
    finally:
        try: os.remove(p)
        except OSError: pass
    if r.returncode: raise RuntimeError((r.stdout + r.stderr)[-600:])
    vt = open(os.path.join(lean, "DesignRules", "Values.lean"), encoding="utf-8").read(); a = vt.index("def ValueId.all : List ValueId := [")
    order = re.findall(r"\.(\w+)", vt[a + 34:vt.index("\n]", a)])
    groups = re.findall(r"\[([^\[\]]*)\]", r.stdout.strip()[1:-1])
    out = [[order[int(i)] for i in re.findall(r"\d+", g)] for g in groups]
    if len(out) != len(extras): raise RuntimeError("The quick check answered %d lists for %d values: %s" % (len(out), len(extras), r.stdout[:200]))
    return out
