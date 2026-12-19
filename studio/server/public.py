"""Public mode: one switch (STUDIO_PUBLIC=1) that lets the studio stand open on the internet without accounts or payments.

What it does when the switch is on, and nothing at all when it is off:
- a visitor reads and tries; every route that would change what other visitors see answers 403 (read-only);
- each visitor is a browser cookie (`lean_person`, made here when absent): readings, picks and corrections are theirs alone;
- 10 free readings on the studio's key, per cookie and per address, kept in data/public/free.json across restarts;
- limits against abuse, and a ceiling of 10 MB on a picture;
- the operator token (STUDIO_OPERATOR_TOKEN) opens the export of all feedback and the call log; without it they do not exist;
- /mcp is closed, except for a call with a client token of a signed-in person (server/tokens.py): its tools then act on that
  person's account only (their copy of a rule, their own systems, their readings, their key).

Operator settings: STUDIO_PUBLIC=1, STUDIO_OPERATOR_TOKEN, STUDIO_TRUST_PROXY=1 (read the caller's address from the last
X-Forwarded-For entry; set it only behind a proxy that writes that header), STUDIO_CLIENT_ADDRESS_HEADER (the name of a header
in which the edge in front writes the visitor's address and that a caller cannot forge, for example cf-connecting-ip; it wins
over the proxy header), LEAN_ALLOWED_HOSTS (the public host name), and no LEAN_TOKEN.
"""
from __future__ import annotations

import contextvars
import hashlib
import hmac
import json
import os
import re
import secrets as _rnd
import threading
import time
from collections import deque

import logging

from . import accountdb, config, keys, personstore, service, store

log = logging.getLogger("studio.public")

# ---- constants an operator may want to read first (each with its reason)
FREE_READINGS = 10                # enough to judge the tool, small enough to bound the studio's bill
PER_MINUTE = 6                    # one address cannot hold the reading queue (2 at once, config.MAX_QUEUE) for long
PER_HOUR_STUDIO = 60              # the ceiling of what the studio's key pays in an hour, whoever calls (about 2.6 USD at 0.044 per reading)
MAX_PICTURE = 10 * 1024 * 1024    # a screenshot of 2000 pixels is far below this; a larger file is a mistake or an attack
BODY_SLACK = 64 * 1024            # the form or JSON wrapper around the picture

READ_ONLY = "This studio is read-only for visitors."
NO_FREE = "You have used your 10 free readings. Add your own Gemini key to go on."
TOO_BIG = "The picture is larger than 10 MB. Save it smaller, for example as a JPEG of 2000 pixels wide."
CLOSED_MCP = "This studio is read-only for visitors. Sign in and create a token on the Connect page to use the tools."

READING_PATHS = {"/api/assess", "/api/assess/site", "/api/layout/read", "/api/tune/designs"}  # the last: a person's own design is read once, so it counts as a reading
KEY_PATHS = READING_PATHS  # the paths on which the person's own key must reach the reading

# What a visitor may change, and only on what is theirs. Every other write answers 403.
_AID = r"[A-Za-z0-9_-]+"
ALLOWED_WRITES = [
    ("POST", re.compile(r"^/api/(assess|assess/site|layout/read|layout/draw)$")),
    ("DELETE", re.compile(rf"^/api/assessments/{_AID}$")),
    ("POST", re.compile(rf"^/api/assessments/{_AID}/ignore$")),
    ("POST", re.compile(rf"^/api/assessments/{_AID}/share$")),  # a visitor shares the score of their own reading (the owner check applies)
    (None, re.compile(rf"^/api/assessments/{_AID}/corrections/.+$")),
    (None, re.compile(r"^/api/key$")),
    (None, re.compile(r"^/api/tune/.+$")),
    ("POST", re.compile(r"^/api/session$")),
    ("DELETE", re.compile(r"^/api/session$")),
    (None, re.compile(r"^/api/teams(/.*)?$")),  # the teams routes ask for a sign-in themselves: a visitor gets 401 "Sign in to do this."
    ("POST", re.compile(r"^/api/account/(sign-up|sign-in|sign-out)$")),  # a visitor creates an account or signs in: the sign-in service decides
    ("POST", re.compile(r"^/api/account/tokens$")),  # a client token: the route itself asks for a live sign-in (server/tokens.py)
    ("DELETE", re.compile(rf"^/api/account/tokens/{_AID}$")),
]
OPERATOR_PATHS = {"/api/feedback", "/api/log", "/api/operator/request"}
REQUEST_PATH = "/api/operator/request"
ADDRESS_HEADERS = ("host", "x-forwarded-for", "x-forwarded-host", "x-forwarded-proto", "x-real-ip", "forwarded", "via", "cf-connecting-ip", "true-client-ip")
OWNED = re.compile(rf"^/api/assessments/({_AID})(/.*)?$")

VIEWER: contextvars.ContextVar = contextvars.ContextVar("PUBLIC_VIEWER", default=None)
ADMIN = "*operator*"
_lock = threading.RLock()
_owners: dict = {"loaded": None, "map": {}}
_minute: dict[str, deque] = {}
_hour: deque = deque()


def enabled() -> bool:
    return os.environ.get("STUDIO_PUBLIC", "").strip() == "1"


def _dir():
    d = config.data_dir() / "public"
    d.mkdir(parents=True, exist_ok=True)
    return d


# ================================================================== who owns a reading
def _owner_map() -> dict:
    with _lock:
        f = _dir() / "owners.jsonl"
        if _owners["loaded"] != str(f):
            m = {}
            try:
                for line in f.read_text().splitlines():
                    try:
                        r = json.loads(line)
                        m[r["id"]] = r["p"]
                    except (ValueError, KeyError, TypeError):
                        continue
            except OSError:
                pass
            _owners.update(loaded=str(f), map=m)
        return _owners["map"]


def _claim(aid: str, pid: str) -> None:
    with _lock:
        m = _owner_map()
        m[aid] = pid
        with open(_dir() / "owners.jsonl", "a") as fh:
            fh.write(json.dumps({"id": aid, "p": pid}) + "\n")


def _adopt_readings(old: str, new: str) -> None:
    """The readings a browser made before its person signed in go to the account: they follow the person to another browser
    and to a client token, and the bare browser no longer opens them after a sign-out."""
    if not old or old == new or old not in _owner_map().values():
        return
    with _lock:
        m = _owner_map()
        mine = [aid for aid, p in m.items() if p == old]
        if mine:
            with open(_dir() / "owners.jsonl", "a") as fh:
                for aid in mine:
                    m[aid] = new
                    fh.write(json.dumps({"id": aid, "p": new}) + "\n")


def _may_see(aid: str) -> bool:
    v = VIEWER.get()
    if v == ADMIN:
        return True
    return bool(v) and _owner_map().get(aid) == v


# ================================================================== the free count (one small file)
def _free_file():
    return _dir() / "free.json"


def _free_load() -> dict:
    try:
        d = json.loads(_free_file().read_text())
        if isinstance(d, dict):
            return {"people": dict(d.get("people") or {}), "addrs": dict(d.get("addrs") or {})}
    except (OSError, ValueError):
        pass
    return {"people": {}, "addrs": {}}


def _free_save(d: dict) -> None:
    f = _free_file()
    tmp = f.with_name(f"free.json.{os.getpid()}.{_rnd.token_hex(3)}.tmp")
    tmp.write_text(json.dumps(d))
    os.replace(tmp, f)


# The database is the copy that survives an update (accountdb.py, table visitor_state, kind "free", key "count"). The file above is the
# cache and the count of a reading start is decided from it alone, as before. Nothing here calls the database on the event loop or
# inside _lock: a name (a person or an address) seen for the first time after a start is read back by a worker thread (the larger
# value wins, applied when the answer arrives), and every change is written by ONE background writer with a bounded queue.
READBACK_LIMIT = 2.0      # seconds one read-back may take (the limit of its call)
READBACK_THREADS = 8      # read-backs at one time; more wait for the next request
WRITE_QUEUE_MAX = 1000    # names waiting to be written; over it the oldest name is dropped
WRITE_PAUSE = 60          # seconds a name whose write failed is left alone
_free_seen: set = set()   # names read back from the database in this process
_free_flight: set = set()  # names whose read-back is running
_free_wait_until: dict = {}   # name -> time before which its read-back is not tried again
_wq: dict = {}            # name -> [count, not before], in the order of arrival (the oldest first)
_wcv = threading.Condition()
_writer: dict = {"thread": None, "busy": False, "dropped": False}


def _vh(name: str):
    return personstore.visitor_handle(name, accountdb.VISITOR_TIMEOUT)


def _free_names(pid: str, ah) -> list:
    return [("people", pid, pid)] + ([("addrs", ah, "addr:" + ah)] if ah else [])


def _free_enqueue(name: str, n: int) -> None:
    """One write of a count for the background writer. A write for a name that waits replaces it; over WRITE_QUEUE_MAX the oldest goes."""
    with _wcv:
        old = _wq.pop(name, None)
        _wq[name] = [int(n), old[1] if old else 0.0]
        while len(_wq) > WRITE_QUEUE_MAX:
            _wq.pop(next(iter(_wq)))
            if not _writer["dropped"]:
                _writer["dropped"] = True
                log.error("public: the queue of free counts to write is full: the oldest write was dropped")
        if _writer["thread"] is None or not _writer["thread"].is_alive():
            t = threading.Thread(target=_write_loop, name="public-free-writer", daemon=True)
            _writer["thread"] = t
            t.start()
        _wcv.notify_all()


def _write_loop() -> None:
    while True:
        with _wcv:
            while True:
                now = time.time()
                ready = [k for k, v in _wq.items() if v[1] <= now]
                if ready:
                    name = ready[0]
                    n = _wq.pop(name)[0]
                    _writer["busy"] = True
                    break
                _writer["busy"] = False
                _wcv.notify_all()
                _wcv.wait(max(0.05, min([v[1] for v in _wq.values()], default=now + 60) - now))
        try:
            accountdb.put(_vh(name), "free", "count", {"n": n})
        except Exception as ex:
            log.error("public: a free count could not be saved to the database (%s); tried again in %s seconds", type(ex).__name__, WRITE_PAUSE)
            with _wcv:
                if name not in _wq:
                    _wq[name] = [n, time.time() + WRITE_PAUSE]
                else:
                    _wq[name][1] = time.time() + WRITE_PAUSE


def free_wait(timeout: float = 30) -> None:
    """For tests: until the read-backs and the writes that were asked for are done."""
    end = time.time() + timeout
    while time.time() < end:
        with _wcv:
            idle = not _free_flight and not _writer["busy"] and not [1 for v in _wq.values() if v[1] <= time.time()]
        if idle:
            return
        time.sleep(0.02)


def _readback(sect: str, k: str, name: str) -> None:
    """Worker thread: read one name back from the database and apply it (the larger value wins; a larger file teaches the database)."""
    try:
        v = accountdb.get(personstore.visitor_handle(name, READBACK_LIMIT), "free", "count")
        remote = int(v["n"]) if isinstance(v, dict) and str(v.get("n", "")).lstrip("-").isdigit() else 0
        with _lock:
            d = _free_load()
            local = int(d[sect].get(k, 0))
            if remote > local:
                d[sect][k] = remote
                _free_save(d)
        if local > remote:
            _free_enqueue(name, local)
        _free_seen.add(name)
    except Exception as ex:  # the database is down or slow: the file stands, and the name is read again after a pause
        log.error("public: a free count could not be read back (%s)", type(ex).__name__)
        _free_wait_until[name] = time.time() + WRITE_PAUSE
    finally:
        with _lock:
            _free_flight.discard(name)


def free_touch(pid, ah) -> None:
    """Called at each request of a person: start the read-back of a person or an address not seen since the start. Never waits."""
    if not accountdb.visitor_ready():
        return
    for sect, k, name in _free_names(pid, ah) if pid else ([("addrs", ah, "addr:" + ah)] if ah else []):
        with _lock:
            if name in _free_seen or name in _free_flight or len(_free_flight) >= READBACK_THREADS or time.time() < _free_wait_until.get(name, 0.0):
                continue
            _free_flight.add(name)
        threading.Thread(target=_readback, args=(sect, k, name), name="public-free-readback", daemon=True).start()


def _free_push(d: dict, pid: str, ah) -> None:
    if not accountdb.visitor_ready():
        return
    for sect, k, name in _free_names(pid, ah):
        if name in _free_seen:  # never written over a value that was not read
            _free_enqueue(name, int(d[sect].get(k, 0)))


def used(pid: str, addr: str | None) -> int:
    d = _free_load()
    return max(int(d["people"].get(pid, 0)), int(d["addrs"].get(addr, 0)) if addr else 0)


def _addr_hash(ip: str) -> str:
    return hashlib.sha256(("addr:" + ip).encode()).hexdigest()[:24]


def caller_address(scope, headers) -> str:
    name = os.environ.get("STUDIO_CLIENT_ADDRESS_HEADER", "").strip().lower()
    behind = bool((headers.get("via") or "").strip())  # an edge that leaves a via mark (the custom names' proxy) does not write the visitor's address
    if name and not behind:  # the operator names a header that the edge in front writes and a caller cannot forge (Cloudflare: cf-connecting-ip)
        import ipaddress
        try:
            return str(ipaddress.ip_address((headers.get(name) or "").strip()))
        except ValueError:
            pass
    if os.environ.get("STUDIO_TRUST_PROXY", "").strip() == "1":
        xff = (headers.get("x-forwarded-for") or "").split(",")[-1].strip()
        if xff:
            return xff
    if behind:
        return ""  # no address the caller cannot write: the limits count by the person alone
    c = scope.get("client")
    return c[0] if c else "unknown"


class Refused(Exception):
    def __init__(self, status: int, message: str, headers=(), need: str | None = None):
        self.status, self.message, self.headers, self.need = status, message, list(headers), need


def admit_reading(pid: str, ip: str, own_key: bool, now: float | None = None) -> dict:
    """Decide whether one reading may start, and count it. Raises Refused. Returns what to take back if the reading fails to start."""
    now = time.time() if now is None else now
    ah = _addr_hash(ip) if ip else None  # no address: the address count is neither read nor written
    mk = ah or _addr_hash("person:" + pid)  # the key of the minute queue: the address, or the person
    with _lock:
        if not own_key:
            if used(pid, ah) >= FREE_READINGS:
                raise Refused(402, NO_FREE, need="key")
        q = _minute.setdefault(mk, deque())
        while q and q[0] <= now - 60:
            q.popleft()
        if len(q) >= PER_MINUTE:
            wait = max(1, int(q[0] + 60 - now) + 1)
            raise Refused(429, f"Too many readings from your address. Wait {wait} seconds and try again.", [(b"retry-after", str(wait).encode())])
        if not own_key:
            while _hour and _hour[0] <= now - 3600:
                _hour.popleft()
            if len(_hour) >= PER_HOUR_STUDIO:
                wait = max(1, int(_hour[0] + 3600 - now) + 1)
                raise Refused(429, f"The studio has reached its hourly limit of free readings. Try again in about {max(1, wait // 60)} minutes, or add your own Gemini key to go on.",
                              [(b"retry-after", str(wait).encode())])
        q.append(now)
        token = {"minute": (mk, now), "hour": None, "free": None}
        if not own_key:
            _hour.append(now)
            token["hour"] = now
            d = _free_load()
            d["people"][pid] = int(d["people"].get(pid, 0)) + 1
            if ah:
                d["addrs"][ah] = int(d["addrs"].get(ah, 0)) + 1
            _free_save(d)
            _free_push(d, pid, ah)
            token["free"] = (pid, ah)
        return token


def give_back(token: dict) -> None:
    """A reading that was refused after it was admitted (a bad picture, no key) does not count."""
    with _lock:
        ah, t = token["minute"]
        q = _minute.get(ah)
        if q and t in q:
            q.remove(t)
        if token["hour"] is not None and token["hour"] in _hour:
            _hour.remove(token["hour"])
        if token["free"]:
            pid, ah = token["free"]
            d = _free_load()
            d["people"][pid] = max(0, int(d["people"].get(pid, 0)) - 1)
            if ah:
                d["addrs"][ah] = max(0, int(d["addrs"].get(ah, 0)) - 1)
            _free_save(d)
            _free_push(d, pid, ah)


def reset_limits() -> None:
    """For tests: forget the in-memory counters."""
    with _lock:
        _minute.clear()
        _hour.clear()
        _free_seen.clear()
        _free_flight.clear()
        _free_wait_until.clear()
        with _wcv:
            _wq.clear()
        accountdb.reset_visitor()
        _owners.update(loaded=None, map={})


# ================================================================== patches (dormant unless the switch is on)
_installed = False


def install() -> None:
    """Idempotent. Each replacement calls the original when public mode is off."""
    global _installed
    if _installed:
        return
    _installed = True

    orig_local = config.local_mode
    config.local_mode = lambda: False if enabled() else orig_local()  # a visitor is never "the person at the machine": no file paths, one key and one Tune per cookie

    orig_list, orig_get, orig_pic, orig_save, orig_health = store.list_all, store.get, store.picture_path, store.save, service.health

    def list_all(limit=None, offset=0):
        if not enabled():
            return orig_list(limit, offset)
        rows = [r for r in orig_list() if _may_see(r["id"])]
        return rows[offset: offset + limit] if limit else rows[offset:]

    def get(aid):
        return orig_get(aid) if not enabled() or _may_see(aid) else None

    def picture_path(aid, small=False):
        return orig_pic(aid, small) if not enabled() or _may_see(aid) else None

    def save(a, picture):
        r = orig_save(a, picture)
        v = VIEWER.get()
        if enabled() and v and v != ADMIN:
            _claim(a["id"], v)
        return r

    def health():
        h = orig_health()
        if enabled():
            h.update(public=True, token_required=False, locked=False, local_mode=False)
        return h

    store.list_all, store.get, store.picture_path, store.save, service.health = list_all, get, picture_path, save, health


# ================================================================== the middleware
def _send_json(send, status, message, extra=(), need=None):
    body = json.dumps({"error": message, **({"need": need} if need else {})}).encode()

    async def go():
        await send({"type": "http.response.start", "status": status,
                    "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode()), *extra]})
        await send({"type": "http.response.body", "body": body})
    return go()


def _operator_ok(headers) -> bool:
    want = os.environ.get("STUDIO_OPERATOR_TOKEN", "").strip()
    if not want:
        return False
    auth = headers.get("authorization", "")
    given = auth[7:].strip() if auth.lower().startswith("bearer ") else headers.get("x-operator-token", "").strip()
    return bool(given) and hmac.compare_digest(given.encode(), want.encode())


def request_echo(scope, headers) -> dict:
    """What the operator sees of one call: the header names, the values of the address headers only (never a secret), the peer, the address used."""
    peer = scope.get("client")
    return {"names": sorted({k.decode("latin-1").lower() for k, _ in scope["headers"]}),
            "address_headers": {**{n: headers.get(n) for n in ADDRESS_HEADERS}, "cf-ray": "cf-ray" in headers},
            "peer": peer[0] if peer else None, "caller_address": (ca := caller_address(scope, headers)), "address_believed": bool(ca), "public": enabled()}


def write_allowed(method: str, path: str) -> bool:
    return any((m is None or m == method) and rx.match(path) for m, rx in ALLOWED_WRITES)


ACCOUNT_WRITES = re.compile(r"^/api/systems(/[a-z0-9][a-z0-9-]{0,39}/types(/[a-z0-9][a-z0-9-]{0,39})?)?$")


def _account_writes(scope, method: str, path: str) -> bool:
    """A signed-in person may write their own systems and layouts (kept in their account); a visitor stays refused."""
    if not ACCOUNT_WRITES.match(path) or method not in ("POST", "PUT", "DELETE"):
        return False
    from starlette.requests import Request
    from . import accounts
    return accounts.current(Request(scope)) is not None


ACCOUNT_RULES = re.compile(r"^/api/rules(/check|/[A-Za-z0-9_.-]+)?$")


def _account_rules(scope, method: str, path: str):
    """The rules routes a signed-in person may write (their own copy of a rule, a rule of their own, the fast check).
    True for a signed-in person; "sign in" for a visitor when the sign-in service is set up (the 401 sentence); False otherwise, and the old refusal stands."""
    if not ACCOUNT_RULES.match(path) or method not in ("POST", "PUT", "DELETE") or (method == "POST") != (path in ("/api/rules", "/api/rules/check")):
        return False
    from starlette.requests import Request
    from . import accounts
    if accounts.current(Request(scope)) is not None:
        return True
    return "sign in" if accounts.enabled() else False


class TooBig(Exception):
    pass


class PublicMiddleware:
    """Pure ASGI. Sits inside SecurityMiddleware. Passes everything through when STUDIO_PUBLIC is not 1."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not enabled() or scope.get("path", "").startswith("/s/"):  # /s/<token>: the public share page, no person, no cookie
            return await self.app(scope, receive, send)
        method, path = scope["method"], scope.get("path", "")
        headers = {k.decode("latin-1").lower(): v.decode("latin-1") for k, v in scope["headers"]}

        # ---- who is calling: the cookie, made here when the browser has none
        cookies = keys.parse_cookies(headers.get("cookie", ""))
        fresh = None
        state = scope.get("state") or {}
        who = state.get("account")  # set by accounts.AccountMiddleware: a sign-in cookie or a client token
        via_token = bool(state.get("via_token"))  # a call with a token: no cookie is given to it
        if not via_token and not re.fullmatch(r"[A-Za-z0-9_\-]{20,128}", cookies.get(keys.COOKIE, "")):
            fresh = keys.new_cookie_value()
            cookies[keys.COOKIE] = fresh
            joined = (headers.get("cookie", "") + "; " if headers.get("cookie") else "") + f"{keys.COOKIE}={fresh}"
            scope["headers"] = [(k, v) for k, v in scope["headers"] if k != b"cookie"] + [(b"cookie", joined.encode("latin-1"))]
            headers["cookie"] = joined
        pid = keys.for_account(who["id"]) if who else keys.person_id(cookies)  # a signed-in person: readings, free count and key belong to the account
        if who and not via_token and not fresh:
            _adopt_readings(keys.person_id(cookies), pid)  # what this browser read before the sign-in now belongs to the account
        secure = scope.get("scheme") == "https" or headers.get("x-forwarded-proto", "") == "https"

        async def out(msg):
            if fresh and msg["type"] == "http.response.start":
                c = f"{keys.COOKIE}={fresh}; Max-Age={365 * 24 * 3600}; Path=/; HttpOnly; SameSite=Strict" + ("; Secure" if secure else "")
                msg = {**msg, "headers": list(msg.get("headers", [])) + [(b"set-cookie", c.encode())]}
            await send(msg)

        _ip = caller_address(scope, headers)
        free_touch(None if fresh else pid, _addr_hash(_ip) if _ip else None)  # the count of this person and address is read back from the database in a thread, once per start

        # ---- the doors that are shut
        if (path == "/mcp" or path.startswith("/mcp/")) and not (who and via_token):
            return await _send_json(out, 403, CLOSED_MCP)
        operator = _operator_ok(headers)
        if path in OPERATOR_PATHS and not operator:
            return await _send_json(out, 404, "Nothing here. Check the address.")
        if path == REQUEST_PATH:  # answered here, before any reading is counted
            if method != "GET":
                return await _send_json(out, 405, "Use GET.")
            body = json.dumps(request_echo(scope, headers)).encode()
            await out({"type": "http.response.start", "status": 200, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode()), (b"cache-control", b"no-store")]})
            return await out({"type": "http.response.body", "body": body})
        on_mcp = (path == "/mcp" or path.startswith("/mcp/")) and bool(who and via_token)  # a tool call of a token: the tools keep to the person's account
        if method not in ("GET", "HEAD", "OPTIONS") and not on_mcp and not write_allowed(method, path) and not _account_writes(scope, method, path):
            who = _account_rules(scope, method, path)
            if who == "sign in":
                from . import accounts
                return await _send_json(out, 401, accounts.SignInNeeded.sentence)
            if not who:
                from . import accounts
                if accounts.enabled() and ACCOUNT_WRITES.match(path) and method in ("POST", "PUT", "DELETE"):
                    return await _send_json(out, 401, accounts.SignInNeeded.sentence)  # accounts are set up: the page can offer the sign-in
                return await _send_json(out, 403, READ_ONLY)
        m = OWNED.match(path)
        viewer = ADMIN if operator and path in OPERATOR_PATHS else pid
        tok_v = VIEWER.set(viewer)
        cur_tok = None
        try:
            if not who and not via_token and pid and accountdb.visitor_ready():  # a visitor: work is kept in the database and written back on demand
                personstore.visitor_known(pid)  # the folder of this person is a visitor's, known in this process before anything is restored or written
                if not fresh:
                    await personstore.visitor_restore(pid, path, method)
                cur_tok = personstore.CURRENT.set(personstore.visitor_handle(pid))
            if m and not _may_see(m.group(1)):
                return await _send_json(out, 404, f"There is no assessment '{m.group(1)}'.")

            admitted = None
            key_tok = None
            receive_ = receive
            if method == "POST" and path in READING_PATHS:
                ctype = (headers.get("content-type") or "").split(";")[0].strip().lower()
                limit = (MAX_PICTURE * 4 // 3 if ctype == "application/json" else MAX_PICTURE) + BODY_SLACK
                cl = headers.get("content-length")
                if path != "/api/assess/site":
                    if cl and cl.isdigit() and int(cl) > limit:
                        return await _send_json(out, 413, TOO_BIG)
                own = (headers.get(keys.HEADER) or "").strip() or keys.read(pid)
                try:
                    admitted = admit_reading(pid, caller_address(scope, headers), bool(own))
                except Refused as r:
                    return await _send_json(out, r.status, r.message, r.headers, r.need)
                from . import ctx
                key_tok = ctx.person_key_var().set(own)  # also for a site reading: the person's key is used, the studio's never

                if path != "/api/assess/site":
                    seen = 0

                    async def counted():
                        nonlocal seen
                        msg = await receive()
                        if msg["type"] == "http.request":
                            seen += len(msg.get("body", b""))
                            if seen > limit:
                                raise TooBig()
                        return msg
                    receive_ = counted

            state = {"started": False}

            async def tracked(msg):
                if msg["type"] == "http.response.start":
                    state["started"] = True
                    if admitted and msg["status"] >= 400:
                        give_back(admitted)
                await out(msg)

            try:
                await self.app(scope, receive_, tracked)
            except TooBig:
                if admitted:
                    give_back(admitted)
                if not state["started"]:
                    await _send_json(out, 413, TOO_BIG)
            finally:
                if key_tok is not None:
                    from . import ctx
                    ctx.person_key_var().reset(key_tok)
        finally:
            if cur_tok is not None:
                personstore.CURRENT.reset(cur_tok)
            VIEWER.reset(tok_v)
