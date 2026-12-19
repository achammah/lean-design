"""Atomic systems: the types a person adds. `lean` is the built-in system and is read-only.

A system lives in STUDIO_HOME/data/systems/<slug>.json, a list of types (or {"types": [...]}):
  {"id", "system", "level": atom|molecule|organism|template|page, "name", "kind", "line", "note", "picture", "extends"}
The types of the chosen system join the naming question of the next assessment."""
import json
import re

from . import paths

LEVELS = ("atom", "molecule", "organism", "template", "page")


def slug_ok(slug):
    return bool(re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", slug or ""))


def types(system="lean"):
    """The types of one system, as a list of dicts. `lean` and an unknown or unreadable system give []."""
    if system in (None, "", "lean") or not slug_ok(system):
        return []
    path = paths.SYSTEMS_DIR / ("%s.json" % system)
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    items = loaded.get("types", []) if isinstance(loaded, dict) else loaded
    return [t for t in items if isinstance(t, dict) and t.get("id") and t.get("name")]


def naming_options(system):
    """{criteria key: type} for the naming question. The key starts with 't__' so it never meets a component id."""
    return {"t__%s" % re.sub(r"[^A-Za-z0-9_-]", "_", t["id"]): t for t in types(system)}


def describe(t):
    base = t.get("note") or ("a %s" % t.get("kind", "component"))
    return "%s (type of the system %s, a kind of %s). %s" % (t["name"], t.get("system", ""), t.get("extends") or t.get("kind", ""), base)
