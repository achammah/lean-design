"""The limits that the Lean source sets, by rule: `limits("TYPE-5")["bodyTextSize"]` is `(13.0, None)` (at least 13).

    limits(rule_id) -> {value id: (low, high)}     None on an open side; a list of numbers for a value that is a set
    limit_info(rule_id) -> {value id: {"rel", "n", "unit"}}   rel is atLeast, atMost, between, exactly, about, under, oneOf, never
    limit_text(rule_id, name) -> "at least 13 px"

The value ids are the ones that the rule cites in the Lean source (lean/DesignRules/Values.lean). Built into
engine/data/limits.json by `python -m engine.build_data`. A rule that cites no value raises KeyError on every name."""
from functools import lru_cache
import json

from .paths import ENGINE_DATA


@lru_cache(maxsize=1)
def _all():
    with open(ENGINE_DATA / "limits.json", encoding="utf-8") as handle:
        return json.load(handle)


def limit_info(rule_id):
    return _all().get(rule_id, {})


def limits(rule_id):
    out = {}
    for name, v in limit_info(rule_id).items():
        out[name] = tuple(v["n"]) if v["rel"] in ("atLeast", "atMost", "between", "exactly", "about", "under") and isinstance(v["n"], list) \
            and len(v["n"]) == 2 else v["n"]
    return out


def _fmt(x):
    return str(int(x)) if float(x) == int(x) else str(x)


def limit_text(rule_id, name):
    v = limit_info(rule_id)[name]
    n, unit = v["n"], (v["unit"] or "")
    unit = " " + unit if unit and not unit.startswith(":") else unit
    if v["rel"] == "atLeast":
        return "at least %s%s" % (_fmt(n[0]), unit)
    if v["rel"] in ("atMost",):
        return "at most %s%s" % (_fmt(n[1]), unit)
    if v["rel"] == "under":
        return "under %s%s" % (_fmt(n[1]), unit)
    if v["rel"] == "between":
        return "%s to %s%s" % (_fmt(n[0]), _fmt(n[1]), unit)
    if v["rel"] in ("exactly", "about"):
        return "%s%s" % (_fmt(n[0]), unit)
    return ", ".join(_fmt(x) for x in n) if isinstance(n, list) else str(n)
