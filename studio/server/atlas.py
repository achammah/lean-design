"""The built-in `lean` library, read from app/data/atlas.js (window.ATLAS) until the engine gives its own types."""
from __future__ import annotations

import json
import threading

from . import config

_lock = threading.Lock()
_cache: dict = {"mtime": None, "rows": []}
LEVEL = {"atoms": "atom", "molecules": "molecule", "organisms": "organism", "templates": "template", "pages": "page"}


def _rows(a: dict) -> list[dict]:
    rows = []
    for t in a.get("atoms", []):
        rows.append({"id": t["i"], "level": "atom", "name": t["n"], "kind": str(t.get("g", "")).lower(), "line": "", "note": t.get("w", ""),
                     "svg": t.get("svg", ""), "count": int(t.get("c") or 0)})
    comp_level = {}
    for t in a.get("comps", []):
        lvl = LEVEL.get(t.get("l"), t.get("l") or "organism")
        comp_level[t["i"]] = lvl
        rows.append({"id": t["i"], "level": lvl, "name": t["n"], "kind": t["i"], "line": t.get("ty", ""), "note": t.get("w", ""),
                     "svg": t.get("svg", ""), "count": int(t.get("c") or 0)})
    for vid, v in (a.get("vars") or {}).items():
        rows.append({"id": vid, "level": comp_level.get(v.get("k"), "organism"), "name": v.get("n", vid), "kind": v.get("k", ""),
                     "line": v.get("l", ""), "note": "", "svg": v.get("svg", ""), "count": int(v.get("c") or 0), "extends": v.get("k")})
    for t in a.get("tpl", []):
        lvl = "page" if t.get("p") == "pages" else LEVEL.get(t.get("l"), "template")
        svgs = t.get("svg") if isinstance(t.get("svg"), list) else [t.get("svg", "")]
        rows.append({"id": t["i"], "level": lvl, "name": t["n"], "kind": t.get("p", ""), "line": "", "note": t.get("w", ""),
                     "svg": svgs[0] if svgs else "", "svgs": svgs, "devices": t.get("f", []), "count": int(t.get("sc") or 0)})
    for r in rows:
        r.setdefault("extends", None)
        r.update(picture=None, system="lean", readonly=True)
    return rows


def library() -> list[dict]:
    f = config.app_dir() / "data" / "atlas.js"
    try:
        mt = f.stat().st_mtime
    except OSError:
        return []
    with _lock:
        if _cache["mtime"] != mt:
            try:
                s = f.read_text(encoding="utf-8").strip()
                a = json.loads(s[s.index("=") + 1:].rstrip(";").strip())
                _cache.update(mtime=mt, rows=_rows(a))
            except (OSError, ValueError, KeyError):
                _cache.update(mtime=mt, rows=[])
        return _cache["rows"]
