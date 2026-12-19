"""parts(): the finite lists that a rule form is made of (contract F), with plain names. Elements come from the atlas kinds, the measures from the Lean quantities
(one measure = one quantity; its name and sentence are the names of the values that measure it, from rulesvc/names/*.json), the cases are the four finite families."""
import glob, json, os
from . import read

DEVICES = [("phone", "Phone"), ("tablet", "Tablet"), ("desktop", "Desktop")]
INPUTS = [("touch", "Finger"), ("mouse", "Mouse"), ("keys", "Keyboard")]
STATES = [("rest", "At rest"), ("hover", "Pointer over it"), ("pressed", "Pressed"), ("focus", "Has focus"), ("disabled", "Disabled"), ("selected", "Selected"), ("loading", "Loading"), ("error", "In error")]
SCREENS = [("app", "App screen"), ("page", "Web page")]
SCOPE_CASES = {"any": None, "phone": {"device": ["phone"], "input": ["touch"]}, "appScreen": {"screen": ["app"]}, "page": {"screen": ["page"]}}
_ENGINE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine", "data")


def _names():
    out = {}
    for f in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "names", "*.json"))):
        try: d = json.load(open(f, encoding="utf-8"))
        except (OSError, ValueError): continue
        for k, v in d.items():
            if isinstance(v, dict) and v.get("name"): out[k] = v
    return out


def parts(root=None):
    atlas = json.load(open(os.path.join(_ENGINE, "atlas.json"), encoding="utf-8"))
    elements = [{"id": c["i"], "name": c["n"], "group": c.get("g", ""), "level": c.get("l", "")} for c in atlas.get("comps", [])]
    names = _names(); by = {}
    for v in read.values(root).values(): by.setdefault(v["q"], []).append(v)
    measures = []
    for q, vs in sorted(by.items()):
        named = next((names[v["id"]] for v in vs if v["id"] in names), None); unit = next((v["unit"] for v in vs if v["unit"]), "")
        measures.append({"id": q, "name": (named or {}).get("name") or vs[0]["what"], "says": (named or {}).get("says") or vs[0]["what"], "unit": unit,
                         "elements": [], "how": "asked", "ops": ["≥", "≤", "=", "range"], "values": [v["id"] for v in vs], "plain": bool(named)})
    fam = lambda L: [{"id": i, "name": n} for i, n in L]
    return {"elements": elements, "measures": measures, "cases": {"device": fam(DEVICES), "input": fam(INPUTS), "state": fam(STATES), "screen": fam(SCREENS)}}
