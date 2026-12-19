"""Tokens for clients: a signed-in person makes a token (`ld_<id>.<seal>`) for an MCP client or a program, and every call
that carries it (`Authorization: Bearer ld_...`) acts on that person's account.

The token carries its own session. <seal> is the sign-in service's session value sealed (Fernet) under a key derived
(HKDF-SHA256, a fixed label, the id as salt) from the studio's token key. So a token outlives a deploy: the server keeps no file
of tokens. The token key is STUDIO_TOKEN_SECRET; unset, STUDIO_OPERATOR_TOKEN; unset too (a local studio), a random key in
data/accounts/token.key (mode 600). The key is never printed and never logged.
What the person sees (name, day, last use) and whether a token was removed live in their ACCOUNT, one document of kind "token"
per token (key = the id; value = name, day, last use), read and written with the person's own signed token (accountdb). A call
with no document for its id answers 401 "This token is not known." The lookup is kept in memory for 5 minutes per token; a
removal on this server clears it at once. A token ends when the service ends the session (sign-out ends it too).
"""
import asyncio
import base64
import os
import re
import secrets as _rnd
import threading
import time
from datetime import datetime, timezone
from types import SimpleNamespace

from . import accountdb, accounts, config
from .errors import StudioError

PREFIX = "ld_"
UNKNOWN = "This token is not known."
ENDED = "This token has ended. Sign in and create a new one."
MAX_PER_ACCOUNT = 10
LOOKUP_SECONDS = 300      # a removal on another server is seen after this long at most
LAST_WRITE_EVERY = 3600   # the last use is written at most once an hour per token
HELP = ("A token lets a client such as Claude Code act on your account. It is long, about {n} characters: copy it whole. "
        "Signing out ends the sign-in a token was made in, and the token stops with it; then sign in and create a new one. "
        "Remove a token here when you no longer use it.")
_ID = re.compile(r"[A-Za-z0-9_-]{10}")
_lock = threading.Lock()
_seen: dict = {}  # id -> {"until", "doc", "wrote"}


def reset() -> None:
    """Forget the lookups kept in memory (tests, and a new process)."""
    with _lock:
        _seen.clear()


def _secret() -> bytes:
    for name in ("STUDIO_TOKEN_SECRET", "STUDIO_OPERATOR_TOKEN"):
        v = os.environ.get(name, "").strip()
        if v:
            return v.encode()
    d = config.data_dir() / "accounts"
    d.mkdir(parents=True, exist_ok=True)
    os.chmod(d, 0o700)
    f = d / "token.key"
    with _lock:
        try:
            v = f.read_bytes().strip()
            if v:
                return v
        except OSError:
            pass
        v = _rnd.token_urlsafe(48).encode()
        fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "wb") as fh:
            fh.write(v)
        os.chmod(f, 0o600)
        return v


def _fernet(tid: str):
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF
    k = HKDF(algorithm=hashes.SHA256(), length=32, salt=tid.encode(), info=b"lean-design-studio token seal").derive(_secret())
    return Fernet(base64.urlsafe_b64encode(k))


def _seal(tid: str, session: str) -> str:
    return _fernet(tid).encrypt(session.encode()).decode().rstrip("=")


def _open(tid: str, sealed: str):
    try:
        return _fernet(tid).decrypt((sealed + "=" * (-len(sealed) % 4)).encode()).decode()
    except Exception:
        return None


def parse(token: str):
    """(id, seal) of a token of ours, or None."""
    if not token.startswith(PREFIX) or "." not in token:
        return None
    tid, _, sealed = token[len(PREFIX):].partition(".")
    return (tid, sealed) if _ID.fullmatch(tid) and sealed else None


def bearer_of(authorization: str) -> str:
    """The token in an Authorization header, or '' when it is not one of ours."""
    a = (authorization or "").strip()
    t = a[7:].strip() if a[:7].lower() == "bearer " else ""
    return t if t.startswith(PREFIX) and len(t) <= 1200 else ""


def _now_str(now) -> str:
    return datetime.fromtimestamp(now, timezone.utc).strftime("%Y-%m-%d %H:%M")


def _as_time(stamp):
    try:
        return datetime.strptime(stamp, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
    except (TypeError, ValueError):
        return 0.0


def _help() -> str:
    return HELP.format(n=220)  # the longest token measured on the real sign-in service is 218


def _as_request(account, signed):
    return SimpleNamespace(state=SimpleNamespace(account=account, account_token=signed))


def create(request, name: str, session: str) -> tuple[str, dict]:
    """A token for the signed-in person of `request`: its document goes into their account."""
    mine = accountdb.list(request, "token")
    if len(mine) >= MAX_PER_ACCOUNT:
        raise accounts.AccountError(f"You have {MAX_PER_ACCOUNT} tokens. Remove one first.", 400)
    tid = _rnd.token_urlsafe(8)[:10]
    day = _now_str(time.time())[:10]
    accountdb.put(request, "token", tid, {"name": name, "day": day, "last": None})
    return f"{PREFIX}{tid}.{_seal(tid, session)}", {"id": tid, "name": name, "day": day}


def listing(request) -> list[dict]:
    rows = [{"id": r["key"], "name": (r.get("value") or {}).get("name", ""), "day": (r.get("value") or {}).get("day", ""), "last": (r.get("value") or {}).get("last")}
            for r in accountdb.list(request, "token")]
    return sorted(rows, key=lambda r: r["day"])


def remove(request, tid: str) -> bool:
    with _lock:
        _seen.pop(tid, None)
    return bool(accountdb.delete(request, "token", tid))


def authenticate(token: str, origin: str = ""):
    """(account, signed token) for a client token, or the sentence to answer with (a str) when it is not known or has ended."""
    got = parse(token)
    if not got:
        return UNKNOWN
    tid, sealed = got
    session = _open(tid, sealed)
    if not session:
        return UNKNOWN
    account, signed = accounts.resolve(session, origin)
    if not account:
        return ENDED
    now = time.time()
    with _lock:
        hit = _seen.get(tid)
        if hit and hit["until"] <= now:
            hit = None
    if hit is None:
        req = _as_request(account, signed)
        try:
            doc = accountdb.get(req, "token", tid)
        except (accountdb.SaveFailed, accounts.AccountError, StudioError):
            return accounts.SERVICE_DOWN  # the account database did not answer: not a verdict on the token
        if not doc:
            return UNKNOWN  # removed (or never made for this account)
        hit = {"until": now + LOOKUP_SECONDS, "doc": doc, "wrote": _as_time(doc.get("last"))}
        with _lock:
            _seen[tid] = hit
    if now - hit["wrote"] >= LAST_WRITE_EVERY:
        doc = {**hit["doc"], "last": _now_str(now)}
        try:
            accountdb.put(_as_request(account, signed), "token", tid, doc)
            hit["doc"], hit["wrote"] = doc, now
        except Exception:  # the use is not worth a refusal
            pass
    return account, signed


def mount(app) -> None:
    from fastapi import Request
    from fastapi.responses import JSONResponse

    async def body_of(request: Request) -> dict:
        try:
            b = await request.json()
        except Exception:
            b = {}
        return b if isinstance(b, dict) else {}

    def me(request: Request) -> dict:
        if not accounts.enabled():
            raise accounts.AccountError(accounts.NOT_SET_UP, 503)
        return accounts.need(request)

    @app.post("/api/account/tokens")
    async def tokens_create(request: Request):
        account = me(request)
        session = request.cookies.get(accounts.COOKIE, "")
        if not session or accounts.current(request) is None or getattr(request.state, "via_token", False):
            raise accounts.SignInNeeded()  # a token is made from the page, in a live sign-in
        name = str((await body_of(request)).get("name") or "").strip()[:60]
        if not name:
            raise accounts.AccountError("Give the token a name.", 400)
        token, row = await asyncio.to_thread(create, request, name, session)
        r = JSONResponse({"token": token, **row, "note": "Copy it now. It is shown once."})
        r.headers["Cache-Control"] = "no-store"
        return r

    @app.get("/api/account/tokens")
    async def tokens_list(request: Request):
        account = me(request)
        return JSONResponse({"tokens": await asyncio.to_thread(listing, request), "help": _help()}, headers={"Cache-Control": "no-store"})

    @app.delete("/api/account/tokens/{tid}")
    async def tokens_remove(tid: str, request: Request):
        account = me(request)
        if not _ID.fullmatch(tid) or not await asyncio.to_thread(remove, request, tid):
            raise accounts.AccountError("There is no such token.", 404)
        return {"removed": tid}
