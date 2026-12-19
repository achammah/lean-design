"""Real examples of each rule (CONTRACT.md, part B).

    for_rule(rule_id, v=None, limit=12, offset=0) -> {"kept": n, "broken": n, "items": [...]}
    counts() -> {rule id: {"kept": n, "broken": n}}

Both answer from data/examples/index.json, read once (and again only when the file changes). An empty or missing
index answers zeros. The index is written by `python -m examples.build index` from the readings in data/examples/read/.

Only sure verdicts become examples. For each question of a rule, `yes` is the probability the decision model gave to
the good case. A rule is a KEPT example when every question has yes >= KEPT_AT, a BROKEN example when every question
has yes <= BROKEN_AT and the reading named the elements that break it. When engine/rules/cutoffs.json gives a cut-off c
for a question, its band moves with it: kept at c + 0.8 (1 - c), broken at 0.2 c (c = 0.5 gives 0.90 and 0.10).
Rules set aside in data/examples/aside.json show none."""
import json
import os
import re
import threading
from pathlib import Path

STUDIO = Path(os.environ.get("STUDIO_HOME") or Path(__file__).resolve().parent.parent).resolve()
HOME = STUDIO / "data" / "examples"
INDEX = HOME / "index.json"
CUTOFFS = STUDIO / "engine" / "rules" / "cutoffs.json"
KEPT_AT = 0.90
BROKEN_AT = 0.10
FIRST = 12            # in the first twelve items, at most PER_PRODUCT of one product
PER_PRODUCT = 2
SEEN_LIMIT = 120

_lock = threading.Lock()
_cache = {"mtime": None, "index": None}


def safe_key(text):
    return re.sub(r"[^A-Za-z0-9_-]", "_", text)


def question_key(rule_id, ask_key):
    """The key of one question, as engine/decide.py names it (and as cutoffs.json holds it)."""
    return safe_key("%s__%s" % (rule_id, ask_key))[:64]


def load_cutoffs(path=None):
    try:
        loaded = json.loads(Path(path or CUTOFFS).read_text())
    except (OSError, ValueError):
        return {}
    return {k: (v if isinstance(v, (int, float)) else v.get("cut", v.get("cutoff"))) for k, v in loaded.items()
            if isinstance(v, (int, float)) or (isinstance(v, dict) and isinstance(v.get("cut", v.get("cutoff")), (int, float)))}


def band(cut):
    """(kept at, broken at) for one question."""
    if cut is None:
        return KEPT_AT, BROKEN_AT
    return round(cut + 0.8 * (1 - cut), 4), round(0.2 * cut, 4)


def sure_verdict(rule_id, yes, cuts):
    """('kept'|'broken'|None, p) from the yes of every question of one rule."""
    if not yes:
        return None, 0.0
    bands = {k: band(cuts.get(question_key(rule_id, k))) for k in yes}
    if all(yes[k] >= bands[k][0] for k in yes):
        return "kept", round(min(yes.values()), 3)
    if all(yes[k] <= bands[k][1] for k in yes):
        return "broken", round(1 - max(yes.values()), 3)
    return None, 0.0


def _read():
    try:
        mtime = INDEX.stat().st_mtime
    except OSError:
        return {"rules": {}, "pictures": {}}
    with _lock:
        if _cache["mtime"] != mtime:
            try:
                _cache["index"] = json.loads(INDEX.read_text())
            except ValueError:
                _cache["index"] = {"rules": {}, "pictures": {}}
            _cache["mtime"] = mtime
        return _cache["index"]


def counts():
    """{rule id: {"kept": n, "broken": n}} for every rule with at least one example."""
    return {r: {"kept": len(x.get("kept", [])), "broken": len(x.get("broken", []))} for r, x in _read()["rules"].items()}


def _order(items):
    """Surest first, and at most PER_PRODUCT of one product among the first FIRST items."""
    items = sorted(items, key=lambda x: (-x["p"], x["id"]))
    head, rest, seen = [], [], {}
    for item in items:
        product = item.get("product") or item["id"]
        if len(head) < FIRST and seen.get(product, 0) < PER_PRODUCT:
            head.append(item)
            seen[product] = seen.get(product, 0) + 1
        else:
            rest.append(item)
    return head + rest


def _item(example, v, pictures):
    pic = pictures.get(example["pic"], {})
    return {"id": example["pic"], "v": v, "p": example["p"], "pic": "/api/examples/%s.jpg" % example["pic"],
            "size": pic.get("size"), "product": pic.get("product", ""), "maker": pic.get("maker", ""),
            "source": pic.get("source", "Web"), "page": pic.get("page", ""), "device": pic.get("device"),
            "where": example.get("where", []), "names": example.get("names", []), "seen": example.get("seen", "")[:SEEN_LIMIT],
            "judged_by": example.get("verdict", "")}


def for_rule(rule_id, v=None, limit=12, offset=0):
    """The examples of one rule. v: "kept", "broken" or None for both (kept and broken mixed, surest first)."""
    index = _read()
    entry = index["rules"].get(rule_id, {})
    kept, broken = entry.get("kept", []), entry.get("broken", [])
    if v not in (None, "kept", "broken"):
        raise ValueError("v is kept, broken or empty")
    items = ([_item(x, "kept", index["pictures"]) for x in kept] if v in (None, "kept") else []) + \
            ([_item(x, "broken", index["pictures"]) for x in broken] if v in (None, "broken") else [])
    items = _order(items)
    offset, limit = max(0, int(offset or 0)), max(0, int(limit if limit is not None else 12))
    return {"kept": len(kept), "broken": len(broken), "items": items[offset:offset + limit]}


def whatif(rule_id, value_id, n, limit=None):
    """What the limit `n` in place of today's figure `value_id` of a rule does on the library screens (examples/figures.py).
    {"rule", "value", "n", "now", "kept", "broken", "kept_now", "broken_now", "measured", "unmeasured", "moved": [...]}.
    Counts are over the screens where this figure is measured, and say kept or broken for the facts that depend on it."""
    from .figures import whatif as run
    return run(rule_id, value_id, n, limit)


__all__ = ["for_rule", "counts", "whatif", "sure_verdict", "band", "question_key", "load_cutoffs"]
