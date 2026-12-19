"""data/assessments/<id>/{picture.jpg, small.jpg, result.json} and a small index so the list never opens every file."""
from __future__ import annotations

import json
import os
import re
import secrets as _rnd
import shutil
import threading
from pathlib import Path

from PIL import Image

from . import config, images, personstore

_lock = threading.RLock()
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")


def root() -> Path:
    p = config.data_dir() / "assessments"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _atomic_write(path: Path, data: bytes) -> None:
    tmp = path.with_name(path.name + f".{os.getpid()}.{_rnd.token_hex(3)}.tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def summary(a: dict) -> dict:
    return {"id": a["id"], "at": a.get("at"), "score": a.get("score"), "screen": (a.get("screen") or {}).get("name"),
            "screen_id": (a.get("screen") or {}).get("id"), "device": a.get("device"), "size": a.get("size"), "system": a.get("system"),
            "demo": bool(a.get("demo")), "tally": a.get("tally"), "improvements": len(a.get("improvements", [])),
            "marks": {k: v.get("v") for k, v in (a.get("marks") or {}).items() if isinstance(v, dict)}}


def _index_path() -> Path:
    return root() / "index.json"


def _read_index() -> list[dict]:
    p = _index_path()
    try:
        data = json.loads(p.read_text())
        if isinstance(data, list):
            return data
    except (OSError, ValueError):
        pass
    return _rebuild()


def _rebuild() -> list[dict]:
    rows = []
    for d in root().iterdir():
        f = d / "result.json"
        if d.is_dir() and ID_RE.match(d.name) and f.is_file():
            try:
                rows.append(summary(json.loads(f.read_text())))
            except (OSError, ValueError, KeyError):
                continue
    rows.sort(key=lambda r: (r.get("at") or "", r["id"]), reverse=True)
    _atomic_write(_index_path(), json.dumps(rows).encode())
    return rows


def list_all(limit: int | None = None, offset: int = 0) -> list[dict]:
    with _lock:
        rows = _read_index()
    return rows[offset: offset + limit] if limit else rows[offset:]


def new_id(wanted: str | None) -> str:
    with _lock:
        base = wanted if wanted and ID_RE.match(wanted) else None
        if base is None:
            from datetime import datetime
            base = datetime.now().strftime("%m%d-%H%M%S-") + _rnd.token_hex(2)
        i, cand = 1, base
        while (root() / cand).exists():
            i += 1
            cand = f"{base}-{i}"
        return cand


def save(a: dict, picture: Image.Image) -> dict:
    with _lock:
        d = root() / a["id"]
        d.mkdir(parents=True, exist_ok=True)
        _atomic_write(d / "picture.jpg", images.jpeg(picture, config.MAX_WIDTH, 90))
        _atomic_write(d / "small.jpg", images.jpeg(picture, config.SMALL_WIDTH, 82))
        _atomic_write(d / "result.json", json.dumps(a, ensure_ascii=False).encode())
        rows = [r for r in _read_index() if r["id"] != a["id"]]
        rows.insert(0, summary(a))
        _atomic_write(_index_path(), json.dumps(rows).encode())
    personstore.reading_saved(a["id"])  # a signed-in person's reading goes to their account (a thread; a visitor: nothing)
    return a


def _dir(aid: str) -> Path | None:
    if not ID_RE.match(aid or ""):
        return None
    d = root() / aid
    return d if d.is_dir() else None


def get(aid: str) -> dict | None:
    d = _dir(aid)
    if not d or not (d / "result.json").is_file():
        return None
    return json.loads((d / "result.json").read_text())


def picture_path(aid: str, small: bool = False) -> Path | None:
    d = _dir(aid)
    f = d / ("small.jpg" if small else "picture.jpg") if d else None
    return f if f and f.is_file() else None


def delete(aid: str) -> bool:
    with _lock:
        d = _dir(aid)
        if not d:
            return False
        shutil.rmtree(d)
        _atomic_write(_index_path(), json.dumps([r for r in _read_index() if r["id"] != aid]).encode())
        personstore.reading_deleted(aid)
        return True


def save_result(a: dict) -> None:
    """Rewrite result.json of an assessment that exists (an ignore changes it) and its line in the index."""
    with _lock:
        d = _dir(a["id"])
        if not d:
            return
        _atomic_write(d / "result.json", json.dumps(a, ensure_ascii=False).encode())
        rows = [summary(a) if r["id"] == a["id"] else r for r in _read_index()]
        _atomic_write(_index_path(), json.dumps(rows).encode())
    personstore.reading_saved(a["id"])
