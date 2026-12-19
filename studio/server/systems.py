"""Atomic systems and their types: data/systems/<slug>.json. `lean` is built in and read-only."""
from __future__ import annotations

import json
import os
import re
import secrets as _rnd
import threading
from pathlib import Path

from . import config, ports
from .errors import StudioError

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
LEVELS = ("atom", "molecule", "organism", "template", "page")
BUILTIN = "lean"
_lock = threading.RLock()

_DEMO_LEAN = [  # shown only while the engine is a stand-in and has no library()
    {"id": "top-bar", "level": "organism", "name": "Top bar", "kind": "top-bar", "line": "r(logo, spacer, tabs, avatar)", "note": "", "picture": None, "extends": None},
    {"id": "list-item", "level": "molecule", "name": "List item", "kind": "list-item", "line": "r(icon, c(title!, body), button)", "note": "", "picture": None, "extends": None},
    {"id": "button", "level": "atom", "name": "Button", "kind": "button", "line": "r(label)", "note": "", "picture": None, "extends": None},
]


def _dir() -> Path:
    p = config.data_dir() / "systems"
    p.mkdir(parents=True, exist_ok=True)
    return p


def check_slug(slug: str) -> str:
    if not isinstance(slug, str) or not SLUG_RE.match(slug):
        raise StudioError("A system name must be 1 to 40 characters: small letters, digits and dashes, starting with a letter or digit.", 400)
    return slug


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")[:40].strip("-")
    return s or "item"


def _file(slug: str) -> Path:
    return _dir() / f"{check_slug(slug)}.json"


def _atomic(path: Path, obj) -> None:
    tmp = path.with_name(path.name + f".{os.getpid()}.{_rnd.token_hex(3)}.tmp")
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False))
    os.replace(tmp, path)


def _load(slug: str) -> dict:
    f = _file(slug)
    if not f.is_file():
        raise StudioError(f"There is no system called '{slug}'.", 404)
    return json.loads(f.read_text())


def _atlas_types() -> list[dict]:
    """The built-in library as the real engine keeps it (engine.atlas.atomic): atoms and components, without arrangement lines."""
    try:
        import importlib
        a = importlib.import_module("engine.atlas.atomic")
        rows = [{"id": k, "level": "atom", "name": v[0], "kind": v[1].lower(), "line": "", "note": v[2], "picture": None, "extends": None} for k, v in a.ATOMS.items()]
        rows += [{"id": k, "level": v[1], "name": v[0], "kind": v[4] or k, "line": "", "note": v[3], "picture": None, "extends": None} for k, v in a.COMPONENTS.items()]
        return rows
    except Exception:
        return []


_lean_cache: dict = {"key": None, "rows": []}


def _lean_all() -> list[dict]:
    """All built-in types, made once and kept: the atoms from app/data/atlas.js, the four upper levels from the engine."""
    from . import atlas
    eng = ports.engine()
    lib = atlas.library()
    key = (id(eng), len(lib), getattr(eng, "is_demo", False))
    if _lean_cache["key"] == key:
        return _lean_cache["rows"]
    fn = getattr(eng, "library", None)
    types_fn = getattr(eng, "types", None)
    if callable(fn):
        rows = list(fn(None))
    elif callable(types_fn) and not getattr(eng, "is_demo", False):
        rows = [r for r in lib if r["level"] == "atom"] + list(types_fn())
    else:
        rows = lib or (_DEMO_LEAN if getattr(eng, "is_demo", False) else _atlas_types())
    rows = [{"svg": "", "count": 0, **r, "system": BUILTIN, "readonly": True} for r in rows]
    _lean_cache.update(key=key, rows=rows)
    return rows


def lean_types(level: str | None = None) -> list[dict]:
    rows = _lean_all()
    return [r for r in rows if r.get("level") == level] if level else rows


def list_systems() -> list[dict]:
    out = [{"slug": BUILTIN, "name": "Lean", "extends": None, "readonly": True, "types": len(lean_types())}]
    for f in sorted(_dir().glob("*.json")):
        try:
            s = json.loads(f.read_text())
            out.append({"slug": s["slug"], "name": s.get("name", s["slug"]), "extends": s.get("extends"), "readonly": False, "types": len(s.get("types", []))})
        except (OSError, ValueError, KeyError):
            continue
    return out


def create_system(name: str, slug: str | None = None, extends: str | None = None) -> dict:
    name = (name or "").strip()
    if not name or len(name) > 80:
        raise StudioError("Give the system a name of 1 to 80 characters.", 400)
    slug = check_slug(slug or slugify(name))
    if slug == BUILTIN:
        raise StudioError("'lean' is the built-in system and cannot be changed. Pick another name.", 409)
    if extends and extends != BUILTIN and not _file(extends).is_file():
        raise StudioError(f"The system '{extends}' that this one extends does not exist.", 400)
    with _lock:
        if _file(slug).is_file():
            raise StudioError(f"A system called '{slug}' exists already.", 409)
        s = {"slug": slug, "name": name, "extends": extends or None, "types": []}
        _atomic(_file(slug), s)
    return s


def exists(slug: str) -> bool:
    return slug == BUILTIN or (bool(SLUG_RE.match(slug or "")) and _file(slug).is_file())


def _all_types(slug: str) -> list[dict]:
    if slug == BUILTIN:
        return lean_types()
    s = _load(slug)
    own = []
    for t in s.get("types", []):
        t = dict(t, system=slug, count=0)
        d = draw_line(t.get("line", ""))
        t["svg"] = d if isinstance(d, str) else ""
        own.append(t)
    base = [dict(t, inherited=True) for t in _all_types(s["extends"])] if s.get("extends") else []
    return own + base


def list_types(slug: str, level: str | None = None, q: str | None = None, offset: int = 0, limit: int | None = None) -> dict:
    """{"total": n, "types": [...]}: each type with its drawing (svg) and the count of real screens that hold it."""
    if level is not None and level not in LEVELS:
        raise StudioError(f"The level must be one of: {', '.join(LEVELS)}.", 400)
    rows = _all_types(slug)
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


def system_info(slug: str) -> dict:
    if slug == BUILTIN:
        info = {"slug": BUILTIN, "name": "Lean", "extends": None, "readonly": True}
    else:
        s = _load(slug)
        info = {"slug": slug, "name": s.get("name", slug), "extends": s.get("extends"), "readonly": False}
    rows = _all_types(slug)
    info["levels"] = [{"level": l, "count": sum(1 for t in rows if t.get("level") == l)} for l in LEVELS]
    info["total"] = len(rows)
    return info


def _validate_type(slug: str, body: dict, existing_id: str | None = None) -> dict:
    if not isinstance(body, dict):
        raise StudioError("Send the type as a JSON object.", 400)
    name = (body.get("name") or "").strip()
    level = body.get("level")
    line = (body.get("line") or "").strip()
    if not name or len(name) > 80:
        raise StudioError("Give the type a name of 1 to 80 characters.", 400)
    if level not in LEVELS:
        raise StudioError(f"The level must be one of: {', '.join(LEVELS)}.", 400)
    if not line or len(line) > 2000:
        raise StudioError("Give the arrangement line of the type, for example r(icon, c(title!, body), button).", 400)
    svg = draw_line(line)  # the line must draw, else it is refused with the engine's own sentence
    if isinstance(svg, dict):
        raise StudioError(svg["error"], 400)
    tid = existing_id or slugify(body.get("id") or name)
    check_slug(tid)
    kind = (body.get("kind") or tid)[:60]
    ext = body.get("extends") or None
    t = {"id": tid, "system": slug, "count": 0, "svg": svg, "level": level, "name": name, "kind": kind, "line": line,
         "note": str(body.get("note") or "")[:2000], "picture": body.get("picture") or None, "extends": ext}
    return t


def draw_line(line: str, width: int = 320):
    """SVG text, or {"error": plain sentence}."""
    if not isinstance(line, str) or not line.strip():
        return {"error": "Give an arrangement line, for example r(icon, c(title!, body), button)."}
    if len(line) > 2000:
        return {"error": "The line is longer than 2000 characters."}
    try:
        width = max(80, min(int(width), 1600))
        return ports.engine().draw(line.strip(), width)
    except Exception as e:  # the engine's sentence about a bad line
        from .secrets import redact
        msg = redact(str(e)).strip() or "This line cannot be drawn."
        return {"error": msg[:400]}


def _stored(t: dict) -> dict:
    return {k: v for k, v in t.items() if k not in ("svg", "count", "inherited")}


def add_type(slug: str, body: dict) -> dict:
    if slug == BUILTIN:
        raise StudioError("'lean' is built in and read-only. Create your own system and add the type there.", 403)
    with _lock:
        s = _load(slug)
        t = _validate_type(slug, body)
        if any(x["id"] == t["id"] for x in s["types"]):
            raise StudioError(f"The system '{slug}' has a type '{t['id']}' already. Use another name, or change the existing type.", 409)
        s["types"].append(_stored(t))
        _atomic(_file(slug), s)
    return t


def update_type(slug: str, tid: str, body: dict) -> dict:
    if slug == BUILTIN:
        raise StudioError("'lean' is built in and read-only.", 403)
    check_slug(tid)
    with _lock:
        s = _load(slug)
        i = next((i for i, x in enumerate(s["types"]) if x["id"] == tid), None)
        if i is None:
            raise StudioError(f"The system '{slug}' has no type '{tid}'.", 404)
        merged = {**s["types"][i], **{k: v for k, v in (body or {}).items() if k != "id"}}
        t = _validate_type(slug, merged, existing_id=tid)
        s["types"][i] = _stored(t)
        _atomic(_file(slug), s)
    return t


def delete_type(slug: str, tid: str) -> None:
    if slug == BUILTIN:
        raise StudioError("'lean' is built in and read-only.", 403)
    check_slug(tid)
    with _lock:
        s = _load(slug)
        n = len(s["types"])
        s["types"] = [x for x in s["types"] if x["id"] != tid]
        if len(s["types"]) == n:
            raise StudioError(f"The system '{slug}' has no type '{tid}'.", 404)
        _atomic(_file(slug), s)
