"""What a changed figure of a rule does on the library, before the rule is saved (a person must see what a changed
figure does BEFORE it is saved).

    whatif(rule_id, value_id, n) -> {"rule", "value", "n", "now": today's figure, "kept", "broken", "kept_now", "broken_now",
                                     "measured", "unmeasured", "moved": [{"id", "product", "pic", "size", "where", "seen", "value",
                                     "from", "to"}]}

How, with no model call: each library screen that was read keeps its parts (kind, place, size in CSS px). The rule's own
measuring function (engine/rules) is run again on those parts, once with today's figure and once with `n` in its place.
A screen counts as MEASURED for this figure only when
  1. the run with today's figure gives back the very facts stored at the reading (so the parts kept are enough to measure it), and
  2. a fact of the rule depends on this figure (its limit or its outcome changes with it).
Its side at a figure: broken when a fact that depends on the figure fails, kept when all of them hold. Every other screen of
the library is UNMEASURED and counted as such. Only real screens count (no store pictures, no enlarged components for sizes).
`value` of a moved screen is the measured figure that its fact gives ("now"); `seen` the fact's own sentence at `n`."""
import json
import re
import threading
from functools import lru_cache

from . import HOME

READ = HOME / "read"
_lock = threading.Lock()
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


@lru_cache(maxsize=1)
def library():
    """[(id, meta, picture size, Screen rebuilt from the parts kept, stored facts by rule)] of the real library screens."""
    from engine.tagged import Element, Screen
    from .build import PIC, is_component, is_real_screen
    out = []
    for path in sorted(READ.glob("*.json")):
        record = json.loads(path.read_text())
        meta, sc = record.get("meta", {}), record.get("screen")
        if not sc or not is_real_screen(meta, record):
            continue
        w, h = sc["width"], sc["height"]
        elements = []
        for e in record.get("elements", []):
            x0, y0, x1, y1 = e["box"]
            elements.append(Element(id=e["id"], kind=e["kind"], name=e["kind"], level=e["level"],
                                    box=(x0 * w, y0 * h, x1 * w, y1 * h), parent=e["id"].rsplit(".", 1)[0] if "." in e["id"] else "",
                                    text=e.get("text", "")))
        screen = Screen(width=w, height=h, device=sc.get("device", "desktop"), elements=elements)
        pic = PIC / (record["id"] + ".jpg")
        out.append({"id": record["id"], "meta": meta, "component": is_component(meta), "screen": screen,
                    "facts": record.get("facts", {}), "boxes": {e["id"]: e["box"] for e in record.get("elements", [])},
                    "pic": "/api/examples/%s.jpg" % record["id"], "size": record["assessment"].get("size") if not pic.exists() else None,
                    "pic_path": pic})
    return out


def same_fact(a, b):
    """A re-run fact equals a stored one: same words and limit, same outcome, figures within 1 or 2 percent (boxes are kept to 4 decimals)."""
    if NUMBER.sub("#", a["says"]) != NUMBER.sub("#", b["says"]) or a["limit"] != b["limit"] or a["holds"] != b["holds"]:
        return False
    for x, y in zip(NUMBER.findall(a["says"]), NUMBER.findall(b["says"])):
        x, y = float(x), float(y)
        if abs(x - y) > max(1.0, 0.02 * max(abs(x), abs(y))):
            return False
    return True


def run_facts(rule_id, screen, value_id=None, n=None):
    """The rule's facts on a rebuilt screen, with `value_id` set to `n` when given. [] when the function fails on the parts kept."""
    from engine import limits as limits_module
    from engine.rules import all_rules
    fn = all_rules()[rule_id].get("facts")
    if not fn:
        return []
    with _lock:
        original_limits, original_info = limits_module.limits, limits_module.limit_info
        if value_id is not None:
            info = {k: dict(v) for k, v in original_info(rule_id).items()}
            if value_id in info:
                v = info[value_id]
                lo, hi = (v["n"] + [None, None])[:2] if isinstance(v["n"], list) else (v["n"], None)
                if v["rel"] in ("atMost", "under"):
                    v["n"] = [lo, n]
                elif v["rel"] in ("exactly", "about"):
                    v["n"] = [n, n]
                else:
                    v["n"] = [n, hi]

            def limit_info(rid, _info=info, _orig=original_info):
                return _info if rid == rule_id else _orig(rid)

            def limits(rid, _orig=original_limits):
                if rid != rule_id:
                    return _orig(rid)
                return {k: (tuple(v["n"]) if isinstance(v["n"], list) and len(v["n"]) == 2 else v["n"]) for k, v in info.items()}
            limits_module.limit_info, limits_module.limits = limit_info, limits
        try:
            facts = fn(screen) or []
        except Exception:       # a measure that needs what the parts kept do not hold (ink, fill, layout)
            facts = []
        finally:
            limits_module.limits, limits_module.limit_info = original_limits, original_info
    return [{"says": f.says, "limit": f.limit, "holds": f.holds, "at": list(f.at), "now": f.now} for f in facts]


def today(rule_id, value_id):
    from engine.limits import limit_info
    v = limit_info(rule_id).get(value_id)
    if not v:
        raise KeyError("%s cites no value %s" % (rule_id, value_id))
    n = v["n"]
    if isinstance(n, list):
        return n[1] if v["rel"] in ("atMost", "under") else n[0]
    return n


def side(facts, dependent):
    held = [facts[i]["holds"] for i in dependent if i < len(facts)]
    if not held or all(h is None for h in held):
        return None
    return "broken" if any(h is False for h in held) else "kept"


def template(fact):
    return NUMBER.sub("#", fact["says"])


def measure(item, rule_id, value_id, n0, n):
    """(side today, side at n, fact at n) of one library screen, or None when it is unmeasured for this figure.
    A re-run fact is used only when the reading stored the same fact (same words, limit, outcome, figures): a fact that needs
    what the parts kept do not hold (fill, ink) is left out instead of guessed."""
    stored = {template(f): f for f in item["facts"].get(rule_id, [])}
    base = run_facts(rule_id, item["screen"], value_id, n0)
    trusted = [i for i, f in enumerate(base) if template(f) in stored and same_fact(f, stored[template(f)])]
    if not trusted:
        return None                                   # the parts kept cannot reproduce the reading's own facts
    probe = n if n != n0 else (n0 * 2 + 1 if n0 is not None else 1)
    other = run_facts(rule_id, item["screen"], value_id, probe)
    if len(other) != len(base):
        return None
    dependent = [i for i in trusted if base[i]["limit"] != other[i]["limit"] or base[i]["holds"] != other[i]["holds"] or base[i]["says"] != other[i]["says"]]
    if not dependent:
        return None                                   # nothing of this rule that we can trust depends on this figure here
    at_n = run_facts(rule_id, item["screen"], value_id, n) if n != probe else other
    if len(at_n) != len(base):
        return None
    s0, s1 = side(base, dependent), side(at_n, dependent)
    if s0 is None or s1 is None:
        return None
    fact = dict(at_n[dependent[0]])
    fact["at"] = fact["at"] or base[dependent[0]]["at"]          # a fact that now holds names no part: show where it was measured
    return s0, s1, fact


def whatif(rule_id, value_id, n, limit=None):
    """See the module text. `limit` caps the length of `moved` (all by default)."""
    from engine.rules import all_rules
    from .build import size_rule
    if rule_id not in all_rules():
        raise KeyError("no rule %s" % rule_id)
    n0 = today(rule_id, value_id)
    n = float(n)
    out = {"rule": rule_id, "value": value_id, "n": n, "now": n0, "kept": 0, "broken": 0, "kept_now": 0, "broken_now": 0,
           "measured": 0, "unmeasured": 0, "moved": []}
    for item in library():
        if item["component"] and size_rule(rule_id, ""):
            out["unmeasured"] += 1
            continue
        got = measure(item, rule_id, value_id, n0, n)
        if got is None:
            out["unmeasured"] += 1
            continue
        s0, s1, fact = got
        out["measured"] += 1
        out[s1] += 1
        out[s0 + "_now"] += 1
        if s0 != s1:
            meta = item["meta"]
            out["moved"].append({"id": item["id"], "product": meta.get("product", ""), "pic": item["pic"], "size": picture_size(item),
                                 "where": [item["boxes"][i] for i in fact["at"] if i in item["boxes"]][:6], "seen": fact["says"],
                                 "value": fact["now"], "from": s0, "to": s1})
    if limit is not None:
        out["moved"] = out["moved"][:limit]
    return out


def picture_size(item):
    if item["size"]:
        return item["size"]
    from PIL import Image
    with Image.open(item["pic_path"]) as image:
        return list(image.size)


def measured_rules(rules=None):
    """{rule id: [value ids with at least one measured library screen]} (stops at the first measured screen of each value)."""
    from engine.limits import limit_info
    from .build import showable_rules, size_rule
    out = {}
    for rule_id in sorted(rules or showable_rules()):
        for value_id, v in limit_info(rule_id).items():
            if not isinstance(v.get("n"), (list, int, float)):
                continue
            try:
                n0 = today(rule_id, value_id)
            except KeyError:
                continue
            if not isinstance(n0, (int, float)):
                continue
            for item in library():
                if item["component"] and size_rule(rule_id, ""):
                    continue
                if not item["facts"].get(rule_id):
                    continue
                if measure(item, rule_id, value_id, n0, n0) is not None:
                    out.setdefault(rule_id, []).append(value_id)
                    break
    return out
