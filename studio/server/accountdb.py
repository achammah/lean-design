"""The database of an account: one small store of named documents per signed-in person.

Every line belongs to one account and one kind, under one key:
  get(request, kind, key)          -> the saved value (a dict) or None
  list(request, kind)              -> [{"key": str, "value": dict, "updated_at": str}], newest first
  put(request, kind, key, value)   -> the saved value
  delete(request, kind, key)       -> True when a line was removed
  create(request, kind, key, value)-> True when the line was saved, False when the key existed already (nothing is changed)
Each raises accounts.SignInNeeded when nobody is signed in.

Where it lives: the table public.studio_state (user_id, kind, key, value, updated_at) of the Postgres database,
reached through the Data API (NEON_DATA_API_URL) with the person's own token. Row level security in the database
gives each person only their own lines, so no database password is held by this server.
A database error raises SaveFailed (the app answers 502 "Your changes could not be saved. Try again.") and the
service's own error text goes to the log.

Kinds in use (add a line here when a module adds one):
  "system"  a layout system of the person (key = its slug)
  "layout"  one layout of a system (key = "<system slug>/<layout id>")
  "rule"    the person's own copy of one rule (key = the rule id)
  "credits" one event of the person's credits (key = "buy-<checkout session id>" or "use-<reading id>", value {"micro", "day", "what", "at"})
  "design"  one picture a person added to Tune (key = "own-<8 hex>"; value = {"name", "day", "size", "reading": {"score", "verdicts", "marks"}}), see owndesigns.py
  "design-picture"  the picture of that design (same key; value = {"jpeg": base64}, under 300,000 bytes)
  "person"  one file of the person's Tune folder (key = its path in the folder, "<path>#<n>" for the parts of a long one; value = {"text", "sha"}), see personstore.py

Teams (server/teams.py): with a team active on the request (request.state.team_id, from the cookie studio_team) the three SHARED kinds
("rule", "system", "layout") are read and written in the table team_state of that team (team_id, kind, key) instead of the person's own
lines, so the members of a team see and edit the same rules and layouts. Every other kind stays personal. When the database shows that the
person is no longer a member, the request goes back to "Personal" (a read answers from the person's own lines; a write raises TeamLeft)
and the cookie is cleared by the account middleware.

With NEON_DATA_API_URL unset, and in tests, a store in memory stands in (one per process).

VISITORS (STUDIO_PUBLIC=1, a browser with no account): the same four calls work for a handle whose state holds `visitor` = the
person id of the cookie (personstore.visitor_handle). They go to the table public.visitor_state (person, kind, key, value, updated_at)
of the same Data API. A visitor has no sign-in of their own, so the server signs in as ONE service account of the sign-in service
(variables NEON_VISITOR_EMAIL and NEON_VISITOR_PASSWORD), takes its token the way accounts.py does for a person, keeps it in memory
only, and renews it 2 minutes before its end and once on an answer 401. Every call carries `person=eq.<id>`: one visitor never reads
or writes another's lines (_vcall refuses an empty person). No call is made from the event loop or inside a lock of the app: the
callers are worker threads (personstore.py, public.py). A person whose call failed or timed out is left alone for 60 seconds.
Kinds there: "reading", "reading-picture", "person" (as above), and "free" (key "count", value {"n": int}) with person = a person
id or "addr:<address hash>" (public.py). With NEON_DATA_API_URL unset the visitor store is OFF and keeps nothing (visitor_ready()
is False); only the tests turn on a stand-in in memory (STUDIO_TEST_VISITOR_MEMORY=1). The table, its policy and the service account
are made by a person, never by the app.
"""
import datetime
import json
import logging
import os
import threading
import time
from urllib.parse import quote

from . import accounts

log = logging.getLogger("studio.accountdb")

_memory: dict = {}
_visitor_memory: dict = {}   # the stand-in of visitor_state: {data folder: {(person, kind, key): value}} (one data folder per test)
SAVE_FAILED = "Your changes could not be saved. Try again."


class SaveFailed(Exception):
    sentence = SAVE_FAILED
    status = 502


SHARED = ("rule", "system", "layout")  # the kinds a team shares


class TeamLeft(Exception):
    sentence = "You are no longer in that team. You are back in Personal."
    status = 409


def _team(request, kind: str):
    """The id of the active team when this kind is shared and a team is active, else None."""
    tid = getattr(getattr(request, "state", None), "team_id", None)
    return tid if tid and kind in SHARED and _api() else None


def _no_write_after_loss(request, kind: str) -> None:
    """A request that found out it left the team writes nothing: its shared lines are never put in Personal by accident."""
    if kind in SHARED and getattr(getattr(request, "state", None), "team_lost", False):
        raise TeamLeft()


def _gone(request, tid: str) -> bool:
    """True when the person can no longer read the team (not a member): the request goes back to Personal and the cookie is cleared."""
    if _call(request, "GET", f"?id=eq.{_q(tid)}&select=id&limit=1", table="team"):
        return False
    request.state.team_id = None
    request.state.team_lost = True
    return True


def _tcall(request, tid: str, method: str, query: str, body=None, prefer: str = "", read: bool = False):
    """One call on team_state. An empty read or a refusal is checked against the membership: gone -> TeamLeft."""
    try:
        rows = _call(request, method, query, body, prefer, table="team_state")
    except SaveFailed:
        if _gone(request, tid):
            raise TeamLeft()
        raise
    if read and not rows and _gone(request, tid):
        raise TeamLeft()
    return rows


def _api() -> str:
    return os.environ.get("NEON_DATA_API_URL", "").rstrip("/")


# ---- visitors: table visitor_state, one service account, every call bound to one person
VISITOR_TABLE = "visitor_state"
VISITOR_TIMEOUT = 3.0     # seconds one call to the Data API may take (the sign-in service: SIGNIN_TIMEOUT)
SIGNIN_TIMEOUT = 3.0
RENEW_BEFORE = 120        # the service account's token (15 minutes) is renewed this many seconds before its end
BACKOFF = 60              # seconds a person or the service account is left alone after a failed or timed out call
_vlock = threading.Lock()
_vfail: dict = {}         # person -> time before which no call is made for them
_svc_lock = threading.Lock()
_svc: dict = {"token": None, "exp": 0.0, "fail_until": 0.0}   # the service account's token, in memory only


def _service_env():
    return os.environ.get("NEON_VISITOR_EMAIL", "").strip(), os.environ.get("NEON_VISITOR_PASSWORD", "")


def visitor_ready() -> bool:
    """True when a visitor's work is kept in the database: public mode, and the service account is set up (the Data API, the sign-in
    service, the two variables NEON_VISITOR_EMAIL and NEON_VISITOR_PASSWORD). With no Data API the store is OFF and holds nothing;
    only the tests turn the stand-in in memory on (STUDIO_TEST_VISITOR_MEMORY=1)."""
    if os.environ.get("STUDIO_PUBLIC", "").strip() != "1":
        return False
    if not _api():
        return os.environ.get("STUDIO_TEST_VISITOR_MEMORY", "").strip() == "1"
    email, password = _service_env()
    return bool(email and password and accounts.enabled())


def reset_visitor() -> None:
    """A new process (tests): forget the service account's token and the pauses."""
    with _vlock:
        _vfail.clear()
    with _svc_lock:
        _svc.update(token=None, exp=0.0, fail_until=0.0)


def _svc_sign_in(email: str, password: str):
    """(token, end time) of the service account, or (None, 0). Only the statuses are logged."""
    base = accounts._base()
    origin = accounts._origin_of(base)
    status, headers, _ = accounts.http("POST", f"{base}/sign-in/email", {"email": email, "password": password}, {"Origin": origin}, timeout=SIGNIN_TIMEOUT)
    if status != 200:
        log.warning("accountdb: the service account could not sign in (status %s)", status)
        return None, 0.0
    cookie = accounts._session_cookie_of(headers)
    if not cookie:
        log.warning("accountdb: the sign-in of the service account gave no session")
        return None, 0.0
    status, headers, _ = accounts.http("GET", f"{base}/get-session", headers={"Cookie": f"{accounts.SERVICE_COOKIE}={cookie}", "Origin": origin}, timeout=SIGNIN_TIMEOUT)
    token = headers.get("set-auth-jwt") if status == 200 else None
    claims = accounts.verify(token) if token else None
    if not claims:
        log.warning("accountdb: the service account got no usable token (status %s)", status)
        return None, 0.0
    return token, float(claims["exp"])


def service_token(force: bool = False):
    """The service account's token for the Data API, kept in memory, renewed RENEW_BEFORE seconds before its end (and at once when
    force is set after an answer 401). A failed sign-in is not tried again for BACKOFF seconds. Blocks: call it from a worker thread only."""
    email, password = _service_env()
    if not (email and password):
        return None
    with _svc_lock:
        now = time.time()
        if not force and _svc["token"] and now < _svc["exp"] - RENEW_BEFORE:
            return _svc["token"]
        if now < _svc["fail_until"]:
            return None
        try:
            token, exp = _svc_sign_in(email, password)
        except Exception as ex:  # never a reason to fail a reading; the type name only
            log.warning("accountdb: the service account could not sign in (%s)", type(ex).__name__)
            token, exp = None, 0.0
        if not token:
            _svc.update(token=None, exp=0.0, fail_until=time.time() + BACKOFF)
            return None
        _svc.update(token=token, exp=exp, fail_until=0.0)
        return token


def _visitor(request):
    v = getattr(getattr(request, "state", None), "visitor", None)
    return v if isinstance(v, str) and v else None


def _vtimeout(request):
    t = getattr(getattr(request, "state", None), "timeout", None)
    return float(t) if t else VISITOR_TIMEOUT


def _vmem(person: str) -> dict:
    if os.environ.get("STUDIO_TEST_VISITOR_MEMORY", "").strip() != "1":
        raise SaveFailed()  # the stand-in in memory is for tests only: in production nothing is kept in memory
    from . import config
    return _visitor_memory.setdefault(str(config.data_dir()), {}).setdefault(person, {})


def _pause_key(person: str, query: str, body) -> str:
    """The pause after a failed or late call is kept for a person and for the kind of call: the free count ("free") apart from the person's own work,
    so that a slow read-back of the count does not pause that visitor's own store calls."""
    free = "kind=eq.free" in query or (isinstance(body, dict) and body.get("kind") == "free")
    return person + ("#free" if free else "")


def _pause(person: str) -> None:
    with _vlock:
        if len(_vfail) > 10000:
            now = time.time()
            for k in [k for k, v in _vfail.items() if v <= now]:
                del _vfail[k]
        _vfail[person] = time.time() + BACKOFF


def _vcall(person: str, method: str, query: str, body=None, prefer: str = "", timeout: float = VISITOR_TIMEOUT):
    if not person:
        raise SaveFailed()  # never a call that is not bound to one person
    person_key = _pause_key(person, query, body)
    with _vlock:
        if time.time() < _vfail.get(person_key, 0.0):
            raise SaveFailed()  # a call for this person (of this kind) failed or timed out a moment ago
    t0 = time.time()
    try:
        status, text = 0, ""
        for attempt in (0, 1):
            token = service_token(force=bool(attempt))
            if not token or not _api():
                raise SaveFailed()
            headers = {"Authorization": f"Bearer {token}"}
            if prefer:
                headers["Prefer"] = prefer
            status, _, text = accounts.http(method, f"{_api()}/{VISITOR_TABLE}?person=eq.{_q(person)}{query}", body, headers, timeout=timeout)
            if status != 401:
                break  # an answer 401 renews the token once
        if not 200 <= status < 300:
            log.error("accountdb: visitor %s answered %s: %s", method, status, text[:300])
            raise SaveFailed()
        try:
            rows = json.loads(text) if text.strip() else []
        except ValueError:
            log.error("accountdb: visitor %s answered text that is not JSON", method)
            raise SaveFailed()
    except SaveFailed:
        _pause(person_key)
        raise
    if time.time() - t0 > timeout + 0.5:
        _pause(person_key)  # it came, but too late: the next call waits
    return rows


def _vget(person, kind, key, timeout=VISITOR_TIMEOUT):
    if not _api():
        return _vmem(person).get((kind, key))
    rows = _vcall(person, "GET", f"&kind=eq.{_q(kind)}&key=eq.{_q(key)}&select=value&limit=1", timeout=timeout)
    return rows[0]["value"] if rows else None


def _vlist(person, kind, timeout=VISITOR_TIMEOUT):
    if not _api():
        return [{"key": k[1], "value": v, "updated_at": ""} for k, v in _vmem(person).items() if k[0] == kind]
    rows = _vcall(person, "GET", f"&kind=eq.{_q(kind)}&select=key,value,updated_at&order=updated_at.desc", timeout=timeout)
    return [{"key": r["key"], "value": r["value"], "updated_at": r.get("updated_at", "")} for r in rows]


def _vput(person, kind, key, value, timeout=VISITOR_TIMEOUT):
    if not _api():
        _vmem(person)[(kind, key)] = value
        return value
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    rows = _vcall(person, "POST", "&on_conflict=person,kind,key", {"person": person, "kind": kind, "key": key, "value": value, "updated_at": now},
                  "resolution=merge-duplicates,return=representation", timeout=timeout)
    return rows[0]["value"] if rows else value


def _vdelete(person, kind, key, timeout=VISITOR_TIMEOUT) -> bool:
    if not _api():
        return _vmem(person).pop((kind, key), None) is not None
    return bool(_vcall(person, "DELETE", f"&kind=eq.{_q(kind)}&key=eq.{_q(key)}", prefer="return=representation", timeout=timeout))


def _own(request):
    return _memory.setdefault(accounts.need(request)["id"], {})


def _call(request, method: str, query: str, body=None, prefer: str = "", table: str = "studio_state"):
    accounts.need(request)
    token = accounts.token_of(request)
    if not token:
        raise accounts.SignInNeeded()
    headers = {"Authorization": f"Bearer {token}"}
    if prefer:
        headers["Prefer"] = prefer
    status, _, text = accounts.http(method, f"{_api()}/{table}{query}", body, headers)
    if not 200 <= status < 300:
        log.error("accountdb: %s %s answered %s: %s", method, query.split("&")[0], status, text[:500])
        raise SaveFailed()
    try:
        return json.loads(text) if text.strip() else []
    except ValueError:
        log.error("accountdb: %s answered text that is not JSON: %s", method, text[:200])
        raise SaveFailed()


def _q(v: str) -> str:
    return quote(v, safe="")


def get(request, kind: str, key: str):
    if _visitor(request):
        return _vget(_visitor(request), kind, key, _vtimeout(request))
    tid = _team(request, kind)
    if tid:
        try:
            rows = _tcall(request, tid, "GET", f"?team_id=eq.{_q(tid)}&kind=eq.{_q(kind)}&key=eq.{_q(key)}&select=value&limit=1", read=True)
            return rows[0]["value"] if rows else None
        except TeamLeft:
            pass
    if not _api():
        return _own(request).get((kind, key))
    rows = _call(request, "GET", f"?kind=eq.{_q(kind)}&key=eq.{_q(key)}&select=value&limit=1")
    return rows[0]["value"] if rows else None


def list(request, kind: str):  # noqa: A001 (the contract names it list)
    if _visitor(request):
        return _vlist(_visitor(request), kind, _vtimeout(request))
    tid = _team(request, kind)
    if tid:
        try:
            rows = _tcall(request, tid, "GET", f"?team_id=eq.{_q(tid)}&kind=eq.{_q(kind)}&select=key,value,updated_at&order=updated_at.desc", read=True)
            return [{"key": r["key"], "value": r["value"], "updated_at": r.get("updated_at", "")} for r in rows]
        except TeamLeft:
            pass
    if not _api():
        return [{"key": k[1], "value": v, "updated_at": ""} for k, v in _own(request).items() if k[0] == kind]
    rows = _call(request, "GET", f"?kind=eq.{_q(kind)}&select=key,value,updated_at&order=updated_at.desc")
    return [{"key": r["key"], "value": r["value"], "updated_at": r.get("updated_at", "")} for r in rows]


def put(request, kind: str, key: str, value: dict):
    if _visitor(request):
        return _vput(_visitor(request), kind, key, value, _vtimeout(request))
    _no_write_after_loss(request, kind)
    tid = _team(request, kind)
    if tid:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        rows = _tcall(request, tid, "POST", "?on_conflict=team_id,kind,key",
                      {"team_id": tid, "kind": kind, "key": key, "value": value, "updated_at": now},
                      "resolution=merge-duplicates,return=representation")
        return rows[0]["value"] if rows else value
    if not _api():
        _own(request)[(kind, key)] = value
        return value
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    rows = _call(request, "POST", "?on_conflict=user_id,kind,key",
                 {"kind": kind, "key": key, "value": value, "updated_at": now},
                 "resolution=merge-duplicates,return=representation")
    return rows[0]["value"] if rows else value


def delete(request, kind: str, key: str) -> bool:
    if _visitor(request):
        return _vdelete(_visitor(request), kind, key, _vtimeout(request))
    _no_write_after_loss(request, kind)
    tid = _team(request, kind)
    if tid:
        return bool(_tcall(request, tid, "DELETE", f"?team_id=eq.{_q(tid)}&kind=eq.{_q(kind)}&key=eq.{_q(key)}", prefer="return=representation"))
    if not _api():
        return _own(request).pop((kind, key), None) is not None
    rows = _call(request, "DELETE", f"?kind=eq.{_q(kind)}&key=eq.{_q(key)}", prefer="return=representation")
    return bool(rows)


def create(request, kind: str, key: str, value: dict) -> bool:
    """Save a line only when its key does not exist yet; True when it was saved, False when it was there (so a purchase is never counted twice)."""
    _no_write_after_loss(request, kind)
    tid = _team(request, kind)
    if tid:
        now = datetime.datetime.now(datetime.timezone.utc).isoformat()
        return bool(_tcall(request, tid, "POST", "?on_conflict=team_id,kind,key",
                           {"team_id": tid, "kind": kind, "key": key, "value": value, "updated_at": now},
                           "resolution=ignore-duplicates,return=representation"))
    if not _api():
        mem = _own(request)
        if (kind, key) in mem:
            return False
        mem[(kind, key)] = value
        return True
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    rows = _call(request, "POST", "?on_conflict=user_id,kind,key",
                 {"kind": kind, "key": key, "value": value, "updated_at": now},
                 "resolution=ignore-duplicates,return=representation")
    return bool(rows)
