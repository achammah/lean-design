"""Where a rule is asked: one table, engine/data/scope.json (rule -> devices, element kinds, screen jobs).

`skip_reason(rule_id, screen)` is None when the rule is asked on this screen, else the reason in a few words. A rule about a phone is
asked on a phone screen only; a rule about a page deep in the product only on a detail page (or where a path of places stands); a rule
about an open flow or layer only when one is open. The rule helpers extend the table (or the `about` of their entries) as they learn it."""
import json
from functools import lru_cache

from .paths import ENGINE_DATA


@lru_cache(maxsize=1)
def table():
    with open(ENGINE_DATA / "scope.json", encoding="utf-8") as handle:
        return {k: v for k, v in json.load(handle).items() if not k.startswith("_")}


@lru_cache(maxsize=1)
def blind_keys():
    """The questions "RULE.key" that a still picture cannot judge (engine/data/scope.json, `_blind`): never asked, and never a change."""
    with open(ENGINE_DATA / "scope.json", encoding="utf-8") as handle:
        return frozenset(json.load(handle).get("_blind", {}).get("keys", ()))


@lru_cache(maxsize=1)
def wall_rules():
    """The rules of a wall of media: those that the atlas lists for the gallery and media layouts."""
    from . import data
    comps = {c["i"]: c for c in data.atlas()["comps"]}
    return frozenset(r for k in ("gallery", "media") for r in comps.get(k, {}).get("r", ()))


def level_of(rule_id):
    """page, group, kind or part: the level on which the rule is asked (column `level` of the table)."""
    return table().get(rule_id, {}).get("level", "page")


def kinds_for(rule_id, key):
    """The element kinds that a question speaks of (column `kinds` of its row "RULE.key"), or None when it names none."""
    return table().get("%s.%s" % (rule_id, key), {}).get("kinds")


def skip_reason(rule_id, screen, key=None):
    """None when the rule (or, with `key`, one question of it: row "RULE.key") is asked on this screen, else the reason."""
    if key and "%s.%s" % (rule_id, key) in blind_keys():
        return "a picture cannot show it"
    if getattr(screen, "wall", False) and rule_id not in wall_rules():
        return "a wall of media has its own rules"
    row = table().get("%s.%s" % (rule_id, key)) if key and "%s.%s" % (rule_id, key) in table() else table().get(rule_id)
    if not row:
        return None
    if row.get("devices") and screen.device not in row["devices"]:
        return "speaks about a %s screen" % " or ".join(row["devices"])
    present = getattr(screen, "present", None)
    if row.get("things") and present is not None and not set(row["things"]) & present:
        return "no %s on this screen" % " or ".join(row["things"])
    kinds = {e.kind for e in screen.elements}
    has_needed = bool(set(row.get("needs", ())) & kinds)
    screen_id = getattr(screen, "screen_id", "")
    on_screen = any(screen_id.startswith(p) for p in row.get("screens", ()))
    if row.get("screens"):
        if not (on_screen or set(row.get("or_needs", ())) & kinds):
            return "speaks about a deeper page"
    elif row.get("needs") and not has_needed:
        return "no %s on this screen" % " or ".join(row["needs"])
    return None
