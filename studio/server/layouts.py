"""Real screens that use a layout: app/data/atlas-pictures.js links each read screen to the layouts of its parts; the pictures stand in app/shots/f (never in git).
A public copy has neither: every answer is then empty."""
from __future__ import annotations

import io
import json
import re
import threading
from pathlib import Path

from . import config

_lock = threading.Lock()
_cache: dict = {"mtime": None, "pics": {}, "by": {}}
SIDE = 1400


def _load() -> dict:
    f = config.app_dir() / "data" / "atlas-pictures.js"
    try:
        mt = f.stat().st_mtime
    except OSError:
        return _cache
    with _lock:
        if _cache["mtime"] != mt:
            s = f.read_text(encoding="utf-8")
            pics = json.JSONDecoder().raw_decode(s[s.index("{"):].replace("<\\/", "</"))[0]
            by: dict = {}
            for pid, p in pics.items():
                seen = set()
                for c in p.get("c", []):  # [kind, box, layout, how many, note, line]
                    for key in (c[2], c[0]):
                        if key and key not in seen:
                            seen.add(key)
                            by.setdefault(key, []).append((pid, c[1], int(c[3] or 1), c[4] if len(c) > 4 else ""))
                for t in p.get("t", []):
                    by.setdefault(t, []).append((pid, None, 1, p.get("y", "")))
            _cache.update(mtime=mt, pics=pics, by=by)
    return _cache


def _file(pid: str) -> Path | None:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_\-]{0,80}", pid or ""):
        return None
    f = config.app_dir() / "shots" / "f" / f"{pid}.jpg"
    return f if f.is_file() else None


def examples(type_id: str, limit: int = 12, offset: int = 0) -> dict:
    """{"total", "items": [{"id","pic","size","product","page","device","box","count","note"}]}: whole desktop screens first, one of a product before a second one."""
    d = _load()
    rows = [(pid, box, n, note) for pid, box, n, note in d["by"].get(type_id, []) if _file(pid)]
    def rank(r):
        p, b = d["pics"][r[0]], r[1]
        area = (b[2] - b[0]) * (b[3] - b[1]) if b else 1
        whole = p.get("a") == [0.0, 0.0, 1.0, 1.0]
        return (not whole, p.get("d") != "desktop", -min(area, .5))
    rows.sort(key=rank)
    first, rest, seen = [], [], set()
    for r in rows:
        name = d["pics"][r[0]].get("n", "").split(":")[0].lower()
        (rest if name in seen else first).append(r)
        seen.add(name)
    rows = first + rest
    items = []
    for pid, box, n, note in rows[max(0, offset):max(0, offset) + max(1, min(60, limit))]:
        p = d["pics"][pid]
        items.append({"id": pid, "pic": f"/api/layouts/pictures/{pid}.jpg", "size": [round(p["s"][0] * p["a"][2]), round(p["s"][1] * p["a"][3])], "product": re.split(r":| [\u2013\u2014-] ", p.get("n", ""))[0].strip(),
                      "page": p.get("u") if str(p.get("u", "")).startswith("https://") else None, "device": p.get("d"), "box": box, "count": n, "note": note})
    return {"total": len(rows), "items": items}


def picture(pid: str) -> bytes | None:
    """The screen without its frame, at most 1400 px wide; made once, then kept in data/layouts."""
    f = _file(pid)
    p = _load()["pics"].get(pid)
    if not f or not p:
        return None
    out = config.data_dir() / "layouts" / f"{pid}.jpg"
    if out.is_file() and out.stat().st_mtime >= f.stat().st_mtime:
        return out.read_bytes()
    from PIL import Image
    im = Image.open(f).convert("RGB")
    (w, h), a = im.size, p["a"]
    im = im.crop((int(a[0] * w), int(a[1] * h), int((a[0] + a[2]) * w), int((a[1] + a[3]) * h)))
    k = min(1.0, SIDE / im.width)
    if k < 1:
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=84, optimize=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    tmp.write_bytes(b.getvalue())
    tmp.replace(out)
    return b.getvalue()
