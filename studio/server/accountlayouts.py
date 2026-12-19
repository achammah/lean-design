"""Systems and layouts of a signed-in person, kept in the database (accountdb), never on the server's disk.

Kinds: "system" (key = slug; value = {slug, name, extends}) and "layout" (key = "<slug>/<layout id>"; value = the stored type,
the line included, without its drawing: the drawing is made from the line at read time, as for a disk system).
The built-in system `lean` is read-only for everyone and is read from systems.py as before.
Nobody signed in: `signed(request)` is False and the routes use systems.py as before.
"""
from __future__ import annotations

from . import accountdb, accounts, systems
from .errors import StudioError

BUILTIN = systems.BUILTIN
_LEAN_READONLY = "'lean' is built in and read-only."


def signed(request) -> bool:
    return accounts.current(request) is not None


def _system(request, slug: str) -> dict:
    s = accountdb.get(request, "system", slug) if systems.SLUG_RE.match(slug or "") else None
    if s is None:  # another person's slug and a slug nobody made look the same
        raise StudioError(f"There is no system called '{slug}'.", 404)
    return s


def _layouts(request, slug: str) -> list[dict]:
    pre = slug + "/"
    rows = [r for r in accountdb.list(request, "layout") if r["key"].startswith(pre)]
    return [r["value"] for r in reversed(rows)]  # the store lists newest first; the page shows them in the order they were added


def _all_types(request, slug: str, seen=()) -> list[dict]:
    if slug == BUILTIN:
        return systems.lean_types()
    s = _system(request, slug)
    own = []
    for t in _layouts(request, slug):
        t = dict(t, system=slug, count=0)
        d = systems.draw_line(t.get("line", ""))
        t["svg"] = d if isinstance(d, str) else ""
        own.append(t)
    ext = s.get("extends")
    base = [dict(t, inherited=True) for t in _all_types(request, ext, seen + (slug,))] if ext and ext not in seen else []
    return own + base


def list_systems(request) -> dict:
    out = [systems.list_systems()[0]]
    for r in reversed(accountdb.list(request, "system")):
        s = r["value"]
        n = len(_layouts(request, s["slug"]))
        out.append({"slug": s["slug"], "name": s.get("name", s["slug"]), "extends": s.get("extends"), "readonly": False, "types": n})
    return {"systems": out}


def create_system(request, b: dict) -> dict:
    name = (b.get("name") or "").strip()
    slug = b.get("slug")
    extends = b.get("extends")
    if not name or len(name) > 80:
        raise StudioError("Give the system a name of 1 to 80 characters.", 400)
    slug = systems.check_slug(slug or systems.slugify(name))
    if slug == BUILTIN:
        raise StudioError("'lean' is the built-in system and cannot be changed. Pick another name.", 409)
    if extends and extends != BUILTIN:
        if not systems.SLUG_RE.match(extends) or accountdb.get(request, "system", extends) is None:
            raise StudioError(f"The system '{extends}' that this one extends does not exist.", 400)
    if accountdb.get(request, "system", slug) is not None:
        raise StudioError(f"A system called '{slug}' exists already.", 409)
    s = {"slug": slug, "name": name, "extends": extends or None, "types": []}
    accountdb.put(request, "system", slug, {"slug": slug, "name": name, "extends": extends or None})
    return s


def exists(request, slug: str) -> bool:
    return slug == BUILTIN or (bool(systems.SLUG_RE.match(slug or "")) and accountdb.get(request, "system", slug) is not None)


def system_one(request, slug: str) -> dict:
    if slug == BUILTIN:
        return systems.system_info(slug)
    s = _system(request, slug)
    rows = _all_types(request, slug)
    return {"slug": slug, "name": s.get("name", slug), "extends": s.get("extends"), "readonly": False,
            "levels": [{"level": l, "count": sum(1 for t in rows if t.get("level") == l)} for l in systems.LEVELS], "total": len(rows)}


def list_types(request, slug: str, level=None, q=None, offset=0, limit=None) -> dict:
    if slug == BUILTIN:
        return systems.list_types(slug, level, q, offset, limit)
    _system(request, slug)
    if level is not None and level not in systems.LEVELS:
        raise StudioError(f"The level must be one of: {', '.join(systems.LEVELS)}.", 400)
    rows = _all_types(request, slug)
    if level:
        rows = [t for t in rows if t.get("level") == level]
    if q:
        needle = q.strip().lower()
        rows = [t for t in rows if needle in f"{t.get('id','')} {t.get('name','')} {t.get('kind','')} {t.get('note','')}".lower()]
    total = len(rows)
    rows = rows[max(0, offset):]
    if limit:
        rows = rows[:limit]
    return {"total": total, "types": rows}


def _key(slug: str, tid: str) -> str:
    return f"{slug}/{tid}"


def add_type(request, slug: str, body: dict) -> dict:
    if slug == BUILTIN:
        raise StudioError("'lean' is built in and read-only. Create your own system and add the type there.", 403)
    _system(request, slug)
    t = systems._validate_type(slug, body)
    if accountdb.get(request, "layout", _key(slug, t["id"])) is not None:
        raise StudioError(f"The system '{slug}' has a type '{t['id']}' already. Use another name, or change the existing type.", 409)
    accountdb.put(request, "layout", _key(slug, t["id"]), systems._stored(t))
    return t


def update_type(request, slug: str, tid: str, body: dict) -> dict:
    if slug == BUILTIN:
        raise StudioError(_LEAN_READONLY, 403)
    systems.check_slug(tid)
    _system(request, slug)
    old = accountdb.get(request, "layout", _key(slug, tid))
    if old is None:
        raise StudioError(f"The system '{slug}' has no type '{tid}'.", 404)
    merged = {**old, **{k: v for k, v in (body or {}).items() if k != "id"}}
    t = systems._validate_type(slug, merged, existing_id=tid)
    accountdb.put(request, "layout", _key(slug, tid), systems._stored(t))
    return t


def delete_type(request, slug: str, tid: str) -> dict:
    if slug == BUILTIN:
        raise StudioError(_LEAN_READONLY, 403)
    systems.check_slug(tid)
    _system(request, slug)
    if not accountdb.delete(request, "layout", _key(slug, tid)):
        raise StudioError(f"The system '{slug}' has no type '{tid}'.", 404)
    return {"deleted": tid}
