"""Accounts: who is signed in.

Other modules use only what is named here:
  current(request) -> {"id": str, "email": str, "name": str} or None when nobody is signed in
  need(request)    -> the same dict, or raises SignInNeeded (the app answers 401 "Sign in to do this.")
  enabled()        -> True when the sign-in service is configured (NEON_AUTH_BASE_URL is set)

The sign-in service is Neon's managed Better Auth. Its address comes from the environment, never from this file:
  NEON_AUTH_BASE_URL   the base address of the sign-in service
  NEON_DATA_API_URL    the address of the Data API of the same database (see accountdb.py)
Neither is a secret. No key and no password of the database is ever needed here: a person's own token opens only that person's lines.

How it works. Only this server talks to the sign-in service; the browser never does. The service's session lives in ONE
cookie of this studio (`studio_account`: HttpOnly, SameSite=Lax, Secure on https). For each request that carries it, the
server asks the service for the person's signed token (the `set-auth-jwt` header of its session route), checks the token
against the service's public keys (EdDSA, issuer and audience = the origin of the base address, expiry) and puts the
person on `request.state.account`. The token is kept in memory for at most 10 minutes per session and is never sent to the page.
Routes: POST /api/account/sign-up, POST /api/account/sign-in, POST /api/account/sign-out, GET /api/account.
"""
import asyncio
import hashlib
import json
import logging
import os
import re
import threading
import time
import urllib.error
import urllib.request
from urllib.parse import urlsplit

log = logging.getLogger("studio.accounts")

COOKIE = "studio_account"
TEAM_COOKIE = "studio_team"  # the team the person works in (server/teams.py); put on the request as state["team_id"]
SERVICE_COOKIE = "__Secure-neon-auth.session_token"  # the name the service gives its session cookie
CACHE_SECONDS = 600
MAX_AGE = 7 * 24 * 3600
NOT_SET_UP = "Accounts are not set up on this studio."
SERVICE_DOWN = "The sign-in service did not answer. Try again."

_cache: dict = {}  # sha256(cookie value) -> {"account", "token", "until"}
_keys: dict = {"keys": {}, "at": 0.0, "for": ""}
_lock = threading.Lock()


class SignInNeeded(Exception):
    """Raised when an act needs an account and nobody is signed in."""

    sentence = "Sign in to do this."
    status = 401


class AccountError(Exception):
    def __init__(self, sentence: str, status: int):
        super().__init__(sentence)
        self.sentence, self.status = sentence, status


def enabled() -> bool:
    return bool(os.environ.get("NEON_AUTH_BASE_URL"))


def _base() -> str:
    return os.environ.get("NEON_AUTH_BASE_URL", "").rstrip("/")


def _origin_of(url: str) -> str:
    p = urlsplit(url)
    return f"{p.scheme}://{p.netloc}"


def reset() -> None:
    """Forget the cached tokens and keys (tests, and a changed service address)."""
    with _lock:
        _cache.clear()
        _keys.update(keys={}, at=0.0, **{"for": ""})


def http(method: str, url: str, body=None, headers=None, timeout: float = 15.0):
    """One call to the service. Returns (status, headers, text); (0, {}, error name) when it cannot be reached."""
    data = None if body is None else json.dumps(body).encode()
    h = {"Accept": "application/json", **(headers or {})}
    if data is not None:
        h.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        r = e
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        return 0, {}, type(e).__name__
    try:
        text = r.read().decode("utf-8", "replace")
    finally:
        r.close()
    return r.status if hasattr(r, "status") else r.code, r.headers, text


# ---- the service's public keys and the token check
def _public_keys(force: bool = False) -> dict:
    import jwt
    base = _base()
    with _lock:
        fresh = _keys["for"] == base and _keys["keys"] and time.time() - _keys["at"] < 3600
        if fresh and not force:
            return _keys["keys"]
        if _keys["for"] == base and force and time.time() - _keys["at"] < 30:
            return _keys["keys"]  # do not hammer the service with unknown key ids
    status, _, text = http("GET", base + "/.well-known/jwks.json")
    if status != 200:
        log.warning("accounts: the public keys could not be read (status %s)", status)
        return _keys["keys"] if _keys["for"] == base else {}
    got = {}
    for k in json.loads(text).get("keys", []):
        try:
            got[k.get("kid", "")] = jwt.PyJWK(k).key
        except Exception as e:  # a key this code cannot read is skipped
            log.warning("accounts: a public key was skipped (%s)", type(e).__name__)
    with _lock:
        _keys.update(keys=got, at=time.time(), **{"for": base})
    return got


def verify(token: str):
    """The claims of a token signed by the service and not expired, else None."""
    import jwt
    try:
        kid = jwt.get_unverified_header(token).get("kid", "")
        keys = _public_keys()
        if kid not in keys:
            keys = _public_keys(force=True)
        if kid not in keys:
            return None
        origin = _origin_of(_base())
        return jwt.decode(token, keys[kid], algorithms=["EdDSA"], audience=origin, issuer=origin,
                          options={"require": ["exp", "iss", "aud", "sub"]})
    except Exception as e:
        log.info("accounts: a token was refused (%s)", type(e).__name__)
        return None


def _account_of(claims: dict) -> dict:
    return {"id": str(claims.get("sub") or claims.get("id")), "email": claims.get("email", ""), "name": claims.get("name", "")}


def _key(cookie: str) -> str:
    return hashlib.sha256(cookie.encode()).hexdigest()


def resolve(cookie: str, origin: str = ""):
    """(account, token) for one session cookie value, or (None, None). Cached for at most CACHE_SECONDS."""
    if not cookie or not enabled():
        return None, None
    k = _key(cookie)
    now = time.time()
    with _lock:
        hit = _cache.get(k)
        if hit and hit["until"] > now:
            return hit["account"], hit["token"]
        _cache.pop(k, None)
    headers = {"Cookie": f"{SERVICE_COOKIE}={cookie}"}
    if origin:
        headers["Origin"] = origin
    status, h, _ = http("GET", _base() + "/get-session", headers=headers)
    token = h.get("set-auth-jwt") if status == 200 else None
    claims = verify(token) if token else None
    if not claims:
        return None, None
    account = _account_of(claims)
    with _lock:
        _cache[k] = {"account": account, "token": token, "until": min(now + CACHE_SECONDS, float(claims["exp"]) - 5)}
    return account, token


def forget(cookie: str) -> None:
    with _lock:
        _cache.pop(_key(cookie), None)


# ---- what other modules use
def current(request):
    """The account of this request, or None."""
    return getattr(getattr(request, "state", None), "account", None)


def need(request):
    account = current(request)
    if not account:
        raise SignInNeeded()
    return account


def token_of(request):
    """The person's signed token for the Data API (server side only), or None."""
    return getattr(getattr(request, "state", None), "account_token", None)


class AccountMiddleware:
    """Pure ASGI: with the account cookie, sets request.state.account (and the token for the database). Without the service, does nothing."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and enabled():
            cookie = ""
            origin = ""
            auth = team = ""
            for k, v in scope["headers"]:
                if k == b"cookie":
                    for part in v.decode("latin-1").split(";"):
                        n, _, val = part.strip().partition("=")
                        if n == COOKIE:
                            cookie = val
                        elif n == TEAM_COOKIE:
                            team = val
                elif k == b"authorization":
                    auth = v.decode("latin-1")
                elif k == b"host":
                    origin = _scheme_for(v.decode("latin-1"), scope.get("scheme") or "http") + "://" + v.decode("latin-1")
            from . import tokens
            bearer = tokens.bearer_of(auth)
            if bearer:  # a client token (server/tokens.py): its person, or one sentence of 401
                got = await asyncio.to_thread(tokens.authenticate, bearer, origin)
                if isinstance(got, str):
                    body = json.dumps({"error": got}).encode()
                    await send({"type": "http.response.start", "status": 401, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
                    return await send({"type": "http.response.body", "body": body})
                st = scope.setdefault("state", {})
                st["account"], st["account_token"], st["via_token"] = got[0], got[1], True
            elif cookie:
                account, token = await asyncio.to_thread(resolve, cookie, origin)
                if account:
                    st = scope.setdefault("state", {})
                    st["account"], st["account_token"] = account, token
            if team and scope.get("state", {}).get("account") and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", team):
                scope["state"]["team_id"] = team  # the database decides whether the person is a member (accountdb.py)
                _send = send

                async def send(msg):  # the person is no longer in that team: back in Personal, the cookie is cleared
                    if msg["type"] == "http.response.start" and scope["state"].get("team_lost"):
                        msg = {**msg, "headers": list(msg["headers"]) + [(b"set-cookie", f"{TEAM_COOKIE}=; Max-Age=0; Path=/; HttpOnly; SameSite=lax".encode())]}
                    await _send(msg)
        if scope["type"] == "http" and (scope.get("state") or {}).get("account"):
            from . import personstore
            return await personstore.readings_around(self.app, scope, receive, send)  # a signed-in person's readings: written back on demand, mirrored after they end
        await self.app(scope, receive, send)


# ---- the routes
_ERRORS = {
    "INVALID_EMAIL_OR_PASSWORD": ("That email or password is not right.", 400),
    "USER_ALREADY_EXISTS_USE_ANOTHER_EMAIL": ("An account with this email exists already. Sign in instead.", 409),
    "USER_ALREADY_EXISTS": ("An account with this email exists already. Sign in instead.", 409),
    "PASSWORD_TOO_SHORT": ("The password is too short. Use a longer one.", 400),
    "PASSWORD_TOO_LONG": ("The password is too long. Use a shorter one.", 400),
    "INVALID_EMAIL": ("That email is not valid.", 400),
    "INVALID_PASSWORD": ("That email or password is not right.", 400),
}


def _refusal(status: int, text: str) -> AccountError:
    if status == 0:
        return AccountError(SERVICE_DOWN, 503)
    try:
        j = json.loads(text)
    except ValueError:
        j = {}
    code = str(j.get("code", ""))
    if code in _ERRORS:
        return AccountError(*_ERRORS[code])
    log.warning("accounts: the service refused (status %s, code %s)", status, code or "none")
    return AccountError("That did not work. Check what you typed and try again.", 400 if status < 500 else 502)


def _session_cookie_of(headers) -> str:
    for line in (headers.get_all("Set-Cookie") or []) if hasattr(headers, "get_all") else []:
        first = line.split(";", 1)[0]
        n, _, v = first.partition("=")
        if n.strip() == SERVICE_COOKIE:
            return v.strip()
    return ""


def _on_this_network(host: str) -> bool:
    """True for this machine and for a private address: there the scheme of the request is the real one."""
    import ipaddress
    h = host.strip().lower()
    h = h.split("]")[0].lstrip("[") if h.startswith("[") else (h.rsplit(":", 1)[0] if h.count(":") == 1 else h)
    if h == "localhost":
        return True
    try:
        ip = ipaddress.ip_address(h)
    except ValueError:
        return False
    return ip.is_loopback or ip.is_private


def _scheme_for(host: str, scheme: str) -> str:
    """Behind a hosting edge the request reaches the studio as http although the person uses https, and the edge's own
    proto header says http too. So a public name is always https; only this machine or a private address keeps its scheme."""
    return scheme if _on_this_network(host) else "https"


def _origin(request) -> str:
    host = request.headers.get("host", request.url.netloc)
    return f"{_scheme_for(host, request.url.scheme)}://{host}"


def _secure(request) -> bool:
    host = request.headers.get("host", request.url.netloc)
    return _scheme_for(host, request.url.scheme) == "https" or request.headers.get("x-forwarded-proto", "").split(",")[0].strip() == "https"


def _text(body: dict, name: str) -> str:
    v = body.get(name) if isinstance(body, dict) else None
    return v.strip() if isinstance(v, str) else ""


def adopt_visitor_work(request, account: dict, cookie: str) -> None:
    """After a sign-up or a sign-in: adopt the visitor's Tune work (picks, tunings, corrections) into the account. Never fails the sign-in."""
    try:
        from . import config, keys, personstore, taste
        if config.local_mode() or not account.get("id"):
            return
        visitor = keys.person_id(keys.parse_cookies(request.headers.get("cookie", "")))
        mine, token = resolve(cookie, _origin(request))
        if not visitor or not mine:
            return
        pid = personstore.person_of(mine["id"])
        people = taste.root() / "people"
        log.info("accounts: adopting a visitor's work: %s", personstore.adopt(mine, token, people / visitor, people / pid))
    except Exception as e:  # the sign-in has worked; the work stays with the visitor's folder
        log.warning("accounts: adopting a visitor's work failed (%s)", type(e).__name__)


def mount(app) -> None:
    from fastapi import Request
    from fastapi.responses import JSONResponse

    @app.exception_handler(SignInNeeded)
    async def _need(request, exc):
        return JSONResponse({"error": exc.sentence}, status_code=exc.status)

    @app.exception_handler(AccountError)
    async def _err(request, exc):
        return JSONResponse({"error": exc.sentence}, status_code=exc.status)

    from . import accountdb

    @app.exception_handler(accountdb.SaveFailed)
    async def _save(request, exc):
        return JSONResponse({"error": exc.sentence}, status_code=exc.status)

    async def body_of(request: Request) -> dict:
        try:
            b = await request.json()
        except Exception:
            b = {}
        return b if isinstance(b, dict) else {}

    def answer(request, account, cookie=None):
        r = JSONResponse({"account": account})
        if cookie:
            r.set_cookie(COOKIE, cookie, httponly=True, samesite="lax", secure=_secure(request), path="/", max_age=MAX_AGE)
        return r

    async def enter(request: Request, route: str):
        if not enabled():
            raise AccountError(NOT_SET_UP, 503)
        b = await body_of(request)
        email, password, name = _text(b, "email"), b.get("password") if isinstance(b.get("password"), str) else "", _text(b, "name")
        if not email:
            raise AccountError("Enter your email.", 400)
        if not password:
            raise AccountError("Enter your password.", 400)
        payload = {"email": email, "password": password}
        if route == "sign-up":
            if not name:
                raise AccountError("Enter your name.", 400)
            payload["name"] = name
        status, headers, text = await asyncio.to_thread(
            http, "POST", f"{_base()}/{route}/email", payload, {"Origin": _origin(request)})
        if status != 200:
            raise _refusal(status, text)
        cookie = _session_cookie_of(headers)
        if not cookie:
            log.warning("accounts: the service gave no session cookie")
            raise AccountError("That did not work. Try again.", 502)
        try:
            user = json.loads(text).get("user") or {}
        except ValueError:
            user = {}
        account = {"id": str(user.get("id", "")), "email": user.get("email", email), "name": user.get("name", name)}
        await asyncio.to_thread(adopt_visitor_work, request, account, cookie)
        return answer(request, account, cookie)

    @app.post("/api/account/sign-up")
    async def account_sign_up(request: Request):
        return await enter(request, "sign-up")

    @app.post("/api/account/sign-in")
    async def account_sign_in(request: Request):
        return await enter(request, "sign-in")

    @app.post("/api/account/sign-out")
    async def account_sign_out(request: Request):
        cookie = request.cookies.get(COOKIE, "")
        if cookie and enabled():
            forget(cookie)
            await asyncio.to_thread(http, "POST", _base() + "/sign-out", {},
                                    {"Cookie": f"{SERVICE_COOKIE}={cookie}", "Origin": _origin(request)})
        r = JSONResponse({"account": None})
        r.delete_cookie(COOKIE, path="/", httponly=True, samesite="lax", secure=_secure(request))
        return r

    @app.get("/api/account")
    async def account_get(request: Request):
        account = current(request)
        if account:
            return {"account": account, "enabled": True}
        return {"account": None, "enabled": True} if enabled() else {"account": None}
