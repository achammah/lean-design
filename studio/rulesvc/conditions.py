"""conditions(rid): the limits of a rule as plain sentences with blanks, one for each value that the rule cites. Read only; no Lean.
The words come from what the values hold (quantity, scope, rel, figures, unit) and from rulesvc/names/quantities.json ({"<quantity>": {"part", "measure"}})."""
import json, os, re
from . import read

WHERE = {"any": "any screen", "appScreen": "an app screen", "page": "a web page", "phone": "a phone"}
SIGN = {"atLeast": ("≥", "at least"), "atMost": ("≤", "at most"), "exactly": ("=", "exactly"), "between": ("range", "between"), "about": ("≈", "about"),
        "under": ("<", "under"), "oneOf": ("oneOf", "one of"), "never": ("never", "never")}
_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "names")


def _quantities():
    try: return json.load(open(os.path.join(_DIR, "quantities.json"), encoding="utf-8"))
    except (OSError, ValueError): return {}


_CITE = {}


def _cited(root, vid, forms):
    """The figure as the first citation of the value writes it in the words, digits in its slots: "4.5:1", "14 pt", "8 to 12 px". None when no sentence cites it."""
    import glob
    key = (root, vid)
    if key not in _CITE:
        found = None
        for p in sorted(glob.glob(os.path.join(root, "lean", "DesignRules", "Lib", "*.lean"))):
            m = re.search(r"\.val \.%s 0 \[(.*?)\]" % re.escape(vid), open(p, encoding="utf-8").read())
            if m: found = re.findall(r'\.sep "((?:[^"\\]|\\.)*)"|\.num (\d+)', m.group(1)); break
        _CITE[key] = found
    parts = _CITE[key]
    if not parts or not forms: return None
    f = forms[0]; text = "".join(sep if sep or not num else str(f[int(num)]) if int(num) < len(f) else "" for sep, num in parts)
    text = re.sub(r"^[\s≥≤<>=~≈]+|^(about|at least|at most|under|exactly|over)\s+", "", text.replace("\\n", " ")).strip()
    text = re.sub(r"(\d)(px|pt|ms|rem|em)\b", r"\1 \2", text)
    return text or None


def _figure(rel, forms, unit):
    u = (" " + unit) if unit else ""
    if rel == "between" and forms and len(forms[0]) == 2: return "%s to %s%s" % (forms[0][0], forms[0][1], u)
    if rel == "oneOf": return " / ".join("/".join(map(str, f)) for f in forms) + u
    return (" × ".join(map(str, forms[0])) if forms else "") + u


DEVICE_WORDS = [(r"\b(pointer|mouse|cursor|desktop)\b", "a desktop with a pointer"), (r"\b(touch|finger|thumb|phone|tap)\b", "a touch screen"), (r"\bkeyboard\b", "a keyboard")]
DISTANCE = re.compile(r"\b(gap|space|spacing|apart|between|distance|margin|padding|separation|offset)\b")
SIZEW = re.compile(r"\b(size|target|hit area|height|width)\b")
RATIO = re.compile(r"\b(ratio|contrast|against|share|percent)\b")


def _where(scope, text):
    if scope != "any": return WHERE.get(scope, "any screen")
    for rx, w in DEVICE_WORDS:
        if re.search(rx, text.lower()): return w
    return "any screen"


DIST_PARTS = {"button", "control", "target", "card", "row", "icon", "field", "heading", "label", "link", "tab", "item"}
SIZE_PARTS = {"target", "button", "control", "box", "icon", "card", "bar", "field", "tab", "panel", "sheet", "dialog", "window", "image"}


def _a(part): return "An" if part[:1] in "aeiou" else "A"


def _np(part, art=True):
    """the part as the subject of a sentence: Text, A button, An icon"""
    return part[:1].upper() + part[1:] if part in ("text", "copy") else "%s %s" % (_a(part), part)


def _plural(part): return {"text": "texts", "list": "lists"}.get(part, part + "s")


def _sentence(kind, part, where, word, fig, measure, hay, name=""):
    if kind == "size" and (part == "text" or re.search(r"\b(font|type|text|pt)\b", hay) and not re.search(r"\b(target|button|control|box|hit|leading|line|spacing)\b", hay)): return "Text is %s %s" % (word, fig)
    if "opposite" in hay or "destructive" in hay: return "An accept and a deny button on %s stand %s %s apart" % (where, word, fig)
    if kind == "distance" and part in DIST_PARTS and re.search(r"\b(gap|apart|between|space)\b", hay) and not re.search(r"\b(travel|slide|focus ring|ring)\b", hay): return "Two %s on %s stand %s %s apart" % (_plural(part), where, word, fig)
    if kind == "size" and part in SIZE_PARTS and not re.search(r"\b(stroke|viewport|screen width|middle)\b", hay):
        dim = "high" if "height" in hay and "width" not in hay else "wide" if "width" in hay and "height" not in hay else "high and wide"
        return "%s on %s is %s %s %s" % (_np(part), where, word, fig, dim)
    if kind == "ratio" and part and "contrast" in hay and ":1" in fig: return "%s on %s reaches %s %s against its ground" % (_np(part), where, word, fig)
    lead = "" if where == "any screen" else "On %s, " % where
    return "%s%s: %s %s" % (lead, (name or measure)[:1].upper() + (name or measure)[1:] if not lead else (name or measure), word, fig)


def conditions(rid, root=None):
    """[{value, part, where, measure, op, n, unit, name, sentence}]; sentence is None only when the value has no plain figure (a set or a never)."""
    root = read.repo(root); rule = read.get_rule(rid, root); quant = _quantities(); allv = read.values(root); out = []
    for v in rule["source"]["values"]:
        q = quant.get(v["quantity"]) or {}; info = allv.get(v["id"], {}); nm = _names().get(v["id"], {})
        rel = info.get("rel", "exactly"); op, word = SIGN.get(rel, (v["op"], v["op"]))
        if rel == "between": word = "within"
        part, measure = q.get("part"), q.get("measure") or info.get("what", v["id"])
        hay = " ".join([v["quantity"], measure or "", info.get("what", ""), nm.get("name", ""), nm.get("says", "")]).lower()
        where = _where(v["scope"], (nm.get("name", "") + " " + nm.get("says", "")))
        fig = _cited(root, v["id"], v["forms"]) or _figure(rel, v["forms"], v["unit"])
        u = v["unit"]
        kind = "time" if u in ("s", "ms") else "ratio" if (u == "to 1" or ":1" in fig) else "distance" if u == "px" and DISTANCE.search(hay) else "size" if u in ("px", "pt", "rem", "em") and SIZEW.search(hay) else "other"
        tmpl = _templates().get(v["id"])
        from . import sentences as _S
        sign_used, value_used = _S.prepare(rel, v["forms"], v["unit"], _S.SIGN_OVERRIDE.get(v["id"], word), fig, tmpl or "")
        fx = _S.FIXED.get(v["id"])
        if fx:
            if fx[1] is not None: sign_used = fx[1]
            if fx[2] is not None: value_used = fx[2]
        fits = bool(fig) and rel in ("atLeast", "atMost", "exactly", "between", "under", "about")
        out.append({"value": v["id"], "part": part, "where": where, "measure": measure, "kind": kind, "op": op, "n": v["n"], "forms": v["forms"], "unit": u, "name": info.get("what", v["id"]), "quantity": v["quantity"], "template": tmpl, "fill": {"sign": sign_used, "value": value_used},
                    "sentence": (_render(tmpl, sign_used, value_used) if tmpl else _sentence(kind, part, where, word, fig, measure, hay, nm.get("name", ""))) if (fits or tmpl) else None})
    return out


def _templates():
    from . import sentences
    return sentences.load()


def _render(tmpl, sign, value):
    from . import sentences
    return sentences.render(tmpl, sign, value)


def _names():
    from .parts import _names as names
    return names()
