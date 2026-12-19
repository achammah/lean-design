"""Each person's own Gemini key. Kept in data/keys/ (folder 0700, files 0600).

No token (your own machine): one file. With LEAN_TOKEN: one file for each browser, named by the SHA-256 of a random cookie
(`lean_person`); the cookie value is never written down. A program on a shared server sends the header X-Gemini-Key.
Order for one call: the header, the key this person saved; then the engine falls back to GEMINI_API_KEY and the key file.
"""
from __future__ import annotations

import hashlib
import os
import re
import secrets as _rnd
import threading
from datetime import datetime

from . import config
from .errors import StudioError

COOKIE = "lean_person"
HEADER = "x-gemini-key"
KEY_RE = re.compile(r"^[A-Za-z0-9._\-]{20,200}$")  # Google gives keys of more than one form: the model decides, not the shape
_lock = threading.Lock()
_known: dict = {"mtime": None, "keys": []}


def _dir():
    d = config.data_dir() / "keys"
    d.mkdir(parents=True, exist_ok=True)
    os.chmod(d, 0o700)
    return d


def parse_cookies(header: str) -> dict:
    out = {}
    for part in (header or "").split(";"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def person_id(cookies: dict) -> str | None:
    """Who is calling. None when a shared server has not seen this browser yet."""
    if config.local_mode():
        return "own"
    c = cookies.get(COOKIE, "")
    if not re.fullmatch(r"[A-Za-z0-9_\-]{20,128}", c):
        return None
    return hashlib.sha256(c.encode()).hexdigest()


def for_account(account_id: str) -> str:
    """The name of the key file of a signed-in person's ACCOUNT (the same 64 hex form as a browser's, never equal to one):
    a key saved while signed in is found by the page and by every call with the person's token."""
    return hashlib.sha256(("account:" + str(account_id)).encode()).hexdigest()


def new_cookie_value() -> str:
    return _rnd.token_urlsafe(32)


def _file(pid: str):
    assert re.fullmatch(r"[a-f0-9]{64}|own", pid)
    return _dir() / (pid + ".key")


def read(pid: str | None) -> str | None:
    if not pid:
        return None
    try:
        v = _file(pid).read_text().strip()
        return v or None
    except OSError:
        return None


def since(pid: str | None) -> str | None:
    try:
        return datetime.fromtimestamp(_file(pid).stat().st_mtime).strftime("%Y-%m-%d") if pid else None
    except OSError:
        return None


def save(pid: str, key: str) -> None:
    with _lock:
        f = _file(pid)
        tmp = f.with_name(f.name + f".{os.getpid()}.{_rnd.token_hex(3)}.tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as fh:
            fh.write(key)
        os.replace(tmp, f)
        os.chmod(f, 0o600)


def delete(pid: str | None) -> bool:
    if not pid:
        return False
    with _lock:
        try:
            _file(pid).unlink()
            return True
        except OSError:
            return False


def all_saved() -> list[str]:
    """Every saved key, for the redaction of texts. Re-read only when the folder changed."""
    try:
        d = config.data_dir() / "keys"
        mt = max([d.stat().st_mtime] + [f.stat().st_mtime for f in d.glob("*.key")])
    except (OSError, ValueError):
        return []
    if _known["mtime"] != mt:
        keys = []
        for f in d.glob("*.key"):
            try:
                v = f.read_text().strip()
                if len(v) >= 8:
                    keys.append(v)
            except OSError:
                pass
        _known.update(mtime=mt, keys=keys)
    return _known["keys"]


def resolve(headers) -> str | None:
    """The key of this call: the header, else the key this person saved. headers: a mapping with lower case names, or None."""
    h = headers or {}
    given = (h.get(HEADER) or "").strip()
    if given:
        return given
    return read(person_id(parse_cookies(h.get("cookie", ""))))


def valid_shape(key) -> str:
    if not isinstance(key, str) or not KEY_RE.match(key.strip()):
        raise StudioError("That does not look like a Gemini key. Copy the whole key from Google AI Studio.", 400)
    return key.strip()
