"""Tune picks, tunings and corrections of a signed-in person, kept in their account.

The person's folder on disk (taste.py: data/tune/people/<person>/) stays the working copy; the code that reads and fits is unchanged.
This module mirrors that folder into the account, one document of kind "person" per file:
  key   = the file's path inside the folder (for example "picks.jsonl", "corrections/<reading>.json")
  value = {"text": <the file's text>, "sha": <sha-256 of its bytes>}
A file over MAX_CHARS characters is split into documents "<path>#1", "<path>#2" ... (value also holds "part" and "of").

- person_of(account id): the person of a signed-in request: the sha-256 of "account:<id>" (64 hex characters, so every
  existing check of a person's name holds). It is the same in every browser and after every deploy.
- touched(path): called by taste.py after each write of a file of a person's folder. For a signed-in person a thread
  compares the folder with what the account holds and sends what changed (a new file, a changed file) and deletes what is gone.
  It never blocks and never fails the person's act: a failed call is logged, counted (failures()), and the next write sends it again.
- bind(request): called by taste.person_for for a signed-in request: remembers the person's sign-in for the thread, and on the
  first request in this process rebuilds an absent or empty folder from the account's documents.
- adopt(...): after a sign-up or a sign-in, a visitor's folder is copied to the account's person when the account has
  no work yet and the folder on disk is empty.
A visitor (no account) never reaches the account store from here.
"""
import hashlib
import re
from collections import OrderedDict
import logging
import os
import shutil
import threading
import time
from pathlib import Path
from types import SimpleNamespace

from . import accountdb, accounts

log = logging.getLogger("studio.personstore")

KIND = "person"
MAX_CHARS = 400_000

_lock = threading.Lock()
_handles: dict = {}   # person -> request-like (state.account, state.account_token) of the latest signed-in request
_synced: dict = {}    # person -> {document key: sha of what the account holds}
_running: dict = {}   # person -> {"dirty": bool}
_restored: set = set()
_failures = 0
_threads: list = []


def person_of(account_id: str) -> str:
    return hashlib.sha256(("account:" + str(account_id)).encode()).hexdigest()  # the same name keys.for_account gives (readings, key)


def visitor_handle(pid: str, timeout: float | None = None) -> SimpleNamespace:
    """A request-like for a visitor (a browser with no account): accountdb sends its calls to the visitor table, bound to this person.
    `timeout` (seconds) limits each call of this handle."""
    return SimpleNamespace(state=SimpleNamespace(account=None, account_token=None, visitor=pid, timeout=timeout))


def _pid(h) -> str:
    v = getattr(h.state, "visitor", None)
    return v if v else person_of(h.state.account["id"])


KNOWN_MAX = 50_000   # visitors the process knows at one time; the least recently seen goes first and is known again at its next request
_known_visitors: "OrderedDict[str, None]" = OrderedDict()   # persons that came in through the visitor's cookie path in this process (public.py's middleware)
_unknown_logged: set = set()


def visitor_known(pid: str) -> None:
    """The middleware saw a request of this visitor in this process: their folder may be mirrored to the visitors' store."""
    with _lock:
        _known_visitors[pid] = None
        _known_visitors.move_to_end(pid)
        while len(_known_visitors) > KNOWN_MAX:
            _known_visitors.popitem(last=False)


def visitor_is_known(pid: str) -> bool:
    return pid in _known_visitors


def _is_visitor_folder(pid: str) -> bool:
    """A folder is a visitor's only when this process knows it (never by the shape of its name: an account's person id has the same shape)."""
    return pid in _known_visitors and accountdb.visitor_ready()


def failures() -> int:
    return _failures


def reset() -> None:
    """A new process (tests, and nothing else): forget what is held in memory."""
    global _failures
    wait()
    with _lock:
        _handles.clear(), _synced.clear(), _running.clear(), _restored.clear(), _threads.clear(), _pending.clear(), _rrunning.clear(), _listed.clear(), _rlocks.clear(), _vjobs.clear(), _jobs.clear(), _send_tries.clear(), _known_visitors.clear(), _unknown_logged.clear(), _restore_events.clear(), _sfail.clear()
        for t_ in _timers:
            t_.cancel()
        _timers.clear()
        _failures = 0


def wait(timeout: float = 30) -> None:
    end = time.time() + timeout
    while time.time() < end:
        with _lock:
            alive = [t for t in _threads if t.is_alive()]
            _threads[:] = alive
        if not alive:
            return
        alive[0].join(0.05)


def _handle(account: dict, token) -> SimpleNamespace:
    return SimpleNamespace(state=SimpleNamespace(account=account, account_token=token))


def _count_failure(what: str, ex: Exception, quiet: bool = False) -> None:
    global _failures
    with _lock:
        _failures += 1
    if quiet:
        return  # counted; the line that says it was written by the caller, once per pause
    log.error("personstore: %s failed and is tried again at the next write (%s)", what, type(ex).__name__)


# ---- the folder as documents
def _files(folder: Path) -> dict:
    """{path inside the folder: text} for every readable text file (a temporary file is not one)."""
    out = {}
    if not folder.is_dir():
        return out
    for p in sorted(folder.rglob("*")):
        if not p.is_file() or p.name.endswith(".tmp"):
            continue
        try:
            raw = p.read_bytes()
            raw.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            log.warning("personstore: a file that is not text was left out (%s)", p.name)
            continue
        out[p.relative_to(folder).as_posix()] = raw
    return out


def _documents(files: dict) -> dict:
    """{document key: value} for the files; a long file becomes numbered parts."""
    docs = {}
    for path, raw in files.items():
        text, sha = raw.decode("utf-8"), hashlib.sha256(raw).hexdigest()
        if len(text) <= MAX_CHARS:
            docs[path] = {"text": text, "sha": sha}
        else:
            parts = [text[i:i + MAX_CHARS] for i in range(0, len(text), MAX_CHARS)]
            for n, t in enumerate(parts, 1):
                docs[f"{path}#{n}"] = {"text": t, "sha": sha, "part": n, "of": len(parts)}
    return docs


def _digest(v: dict) -> str:
    return hashlib.sha256((v.get("sha", "") + "|" + str(v.get("part", "")) + "|" + hashlib.sha256(v.get("text", "").encode()).hexdigest()).encode()).hexdigest()


def _send(pid: str, folder: Path) -> None:
    """Compare the folder with what the account holds and send the difference. Raises on a store error (the caller counts it).
    No lock is held: one send runs at a time for a person (_running), and what is noted as sent is noted after each call, under the module lock only."""
    h = _handles.get(pid)
    if h is None:
        return
    want = _documents(_files(folder))
    with _lock:
        have = dict(_synced.setdefault(pid, {}))
    for k, v in want.items():
        d = _digest(v)
        if have.get(k) != d:
            accountdb.put(h, KIND, k, v)
            with _lock:
                _synced.setdefault(pid, {})[k] = d
    for k in [k for k in have if k not in want]:
        accountdb.delete(h, KIND, k)
        with _lock:
            _synced.setdefault(pid, {}).pop(k, None)


SEND_RETRY = (5, 30, 65, 130)   # seconds after which a send that failed is made again (four tries; the 65 is past the 60 s pause of accountdb), so that what the disk holds reaches the account without a new write
_timers: list = []
_send_tries: dict = {}


def _retry_later(pid: str, folder: Path) -> None:
    with _lock:
        n = _send_tries.get(pid, 0)
        if n >= len(SEND_RETRY):
            return
        _send_tries[pid] = n + 1
        t = threading.Timer(SEND_RETRY[n], lambda: touched(folder, folder.parent))
        t.daemon = True
        _timers[:] = [x for x in _timers if x.is_alive()][-1000:]  # the timers that ended are forgotten; at most 1000 are kept
        _timers.append(t)
    t.start()


def _loop(pid: str, folder: Path) -> None:
    while True:
        with _lock:
            _running[pid]["dirty"] = False
        try:
            _send(pid, folder)
        except Exception as ex:  # a store that fails never fails the person's act; what was not sent is never noted as sent (_send notes after each put)
            _count_failure("saving to the account", ex)
            with _lock:
                _running.pop(pid, None)
            _retry_later(pid, folder)
            return
        with _lock:
            _send_tries.pop(pid, None)
            if not _running[pid]["dirty"]:
                _running.pop(pid, None)
                return


def _store_on() -> bool:
    """True when a store is set up at all (the account store or the visitor store). With none, nothing is recorded per person."""
    return accounts.enabled() or accountdb.visitor_ready()


def touched(path, people_root) -> None:
    """A file of a person's folder was written, renamed or removed. `people_root` is the folder that holds the person folders.
    Nothing is sent before this process has rebuilt the folder (the account's copy would be overwritten by a folder that lacks its old files):
    the end of the rebuild merges the folder with the account's copy and sends the union."""
    try:
        rel = Path(path).resolve().relative_to(Path(people_root).resolve())
    except (ValueError, OSError):
        return
    if not rel.parts:
        return
    pid = rel.parts[0]
    if pid not in _handles:
        if not _is_visitor_folder(pid):
            if _store_on():  # store set up: a folder that is neither bound to an account nor known as a visitor's yet. Noted, so that the rebuild merges it; one log line per person
                with _lock:
                    first = pid not in _unknown_logged and len(_unknown_logged) < 10000
                    if first:
                        _unknown_logged.add(pid)
                if first:
                    log.info("personstore: a file of a folder that is neither bound to an account nor known as a visitor's was written; it is not sent")
            return  # store not set up, or a person it does not know: nothing is recorded, nothing is started
        with _lock:
            _handles.setdefault(pid, visitor_handle(pid))  # a visitor's file goes to the visitor table (accountdb.py), never to an account
    folder = Path(people_root) / pid
    kick = False
    with _lock:
        if pid not in _restored:
            pass  # not rebuilt yet: nothing is sent; the end of the rebuild sends the union
            if getattr(_handles[pid].state, "visitor", None) and pid not in _vjobs:
                _vjobs.add(pid)  # a visitor whose first request had no rebuild (a new cookie): the rebuild runs now, in a thread
                kick = True
        elif pid in _running:
            _running[pid]["dirty"] = True
            return
        else:
            _running[pid] = {"dirty": False}
            t = threading.Thread(target=_loop, args=(pid, folder), name="personstore", daemon=True)
            _threads.append(t)
            t.start()
            return
    if kick:
        t = threading.Thread(target=_visitor_job, args=(pid, "/api/tune", "GET"), name="personstore-visitor", daemon=True)
        with _lock:
            _threads.append(t)
        t.start()


# ---- who, and the restore
def _empty(folder: Path) -> bool:
    return not folder.is_dir() or not any(p.is_file() for p in folder.rglob("*"))


def _join(rows: list) -> dict:
    """{path: bytes} from the account's documents (parts put back together, a broken set left out)."""
    whole, parts = {}, {}
    for r in rows:
        k, v = r["key"], r["value"]
        if not isinstance(v, dict) or not isinstance(v.get("text"), str):
            continue
        if "part" in v and "#" in k:
            parts.setdefault(k.rsplit("#", 1)[0], {})[int(v["part"])] = v
        else:
            whole[k] = v
    out = {}
    for k, v in whole.items():
        out[k] = v["text"].encode("utf-8")
    for k, ps in parts.items():
        of = max(int(p.get("of", 0)) for p in ps.values())
        if sorted(ps) == list(range(1, of + 1)):
            out[k] = "".join(ps[i]["text"] for i in range(1, of + 1)).encode("utf-8")
        else:
            log.warning("personstore: a long file has parts missing in the account and was left out")
    return out


def _safe(rel: str) -> bool:
    p = Path(rel)
    return not p.is_absolute() and ".." not in p.parts and bool(p.parts)


def _put_new(dest: Path, raw: bytes) -> bool:
    """Create `dest` with `raw` only when it does not exist, atomically (a temporary file linked into place). True when it was created."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + f".{os.getpid()}.{threading.get_ident()}.restore.tmp")
    tmp.write_bytes(raw)
    try:
        os.link(tmp, dest)
        return True
    except FileExistsError:
        return False
    finally:
        tmp.unlink(missing_ok=True)


def _append_missing(dest: Path, remote: bytes) -> None:
    """An append-only file (picks): the lines of the account that the disk file lacks are appended in ONE write in append mode (compared by the whole
    line). The file is never replaced, so a line a writer appends at the same moment is never lost, and a line that is on both is not written twice.
    The lines come after the disk's own: a reader that needs time order sorts at the read (taste.kept reads the file in order)."""
    have = set(dest.read_bytes().decode("utf-8", "replace").splitlines())
    missing = [x for x in remote.decode("utf-8", "replace").splitlines() if x.strip() and x not in have]
    if not missing:
        return
    with open(dest, "ab") as f:
        f.write(("\n".join(missing) + "\n").encode("utf-8"))


def _restore(pid: str, folder: Path, h) -> bool:
    """Rebuild the folder from the account: ALWAYS read the account and merge, once per person per start of the process, whatever the folder holds.
    True when done (also when the account holds nothing). It never replaces a file: a file the disk lacks is created (exclusively), a picks file
    gets the account's missing lines appended, any other file the disk holds stays. So it is safe to run on any folder. No lock is held.
    When the account cannot be read it returns False and nothing is sent for the person (see touched, _end_restore)."""
    try:
        rows = accountdb.list(h, KIND)
    except Exception as ex:
        _count_failure("reading the account", ex, quiet=True)
        return False
    files = _join(rows)
    folder.mkdir(parents=True, exist_ok=True)
    same = {}
    for rel, raw in files.items():
        if not _safe(rel):
            continue
        dest = folder / rel
        if _put_new(dest, raw):
            same[rel] = raw
            continue
        if rel.endswith(".jsonl"):
            _append_missing(dest, raw)
        try:
            if dest.read_bytes() == raw:
                same[rel] = raw
        except OSError:
            pass
    with _lock:
        have = _synced.setdefault(pid, {})
        for k in [k for k in have if k.split("#")[0] in files and k.split("#")[0] not in same]:
            have.pop(k, None)  # a file that is not the account's copy is not noted as sent
        for k, v in _documents(same).items():
            have[k] = _digest(v)
    return True


_restore_events: dict = {}   # person -> Event of the restore that runs
_sfail: dict = {}            # person -> time before which no restore is tried again
RESTORE_LIMIT = 3.0          # seconds a request waits for a restore
ROUTE_LIMIT = 0.5            # ... on a route that makes a call to the store of its own (the history of a reading): the sum stays under 4 s
SLOW_FAILURE = 1.0           # a restore that failed after this many seconds is not tried again for SLOW_PAUSE seconds
SLOW_PAUSE = 60
QUICK_PAUSE = 5              # a store that refuses at once is not asked again for this many seconds
_ROUTE_CALLS_STORE = re.compile(r"^/api/assessments(/[A-Za-z0-9][A-Za-z0-9_-]{0,63})?$")


def _prune_sfail() -> None:
    """(under _lock) the pauses that are over are forgotten, so the dictionary holds only persons paused now."""
    if len(_sfail) > 1000:
        now = time.time()
        for k in [k for k, v in _sfail.items() if v <= now]:
            del _sfail[k]


def _end_restore(pid: str, h, folder: Path, ok: bool, t0: float) -> None:
    """The end of a rebuild (signed-in or visitor): note it, set the pause after a failure, and on success send the union (every file whose content
    differs from what the account holds; nothing is sent when they are equal). After a failed read nothing is sent."""
    with _lock:
        if ok:
            _restored.add(pid)
            _handles.setdefault(pid, h)
            _sfail.pop(pid, None)
        else:
            took = time.time() - t0
            _prune_sfail()
            _sfail[pid] = time.time() + (SLOW_PAUSE if took >= SLOW_FAILURE else QUICK_PAUSE)
            log.error("personstore: the folder of a person could not be rebuilt from the store; it is not asked again for %s seconds", SLOW_PAUSE if took >= SLOW_FAILURE else QUICK_PAUSE)
    if ok:
        touched(folder, folder.parent)


def _start_restore(pid: str, h, folder: Path, on_done=None):
    """Start the rebuild of a person's folder in a thread, unless it is done, running or paused. Returns (event, started).
    Never blocks. `on_done` is called from the thread when it ends (readings_around uses it to wake the request on the loop)."""
    with _lock:
        if pid in _restored:
            return None, False
        ev = _restore_events.get(pid)
        if ev is not None:
            return ev, False
        if time.time() < _sfail.get(pid, 0.0):
            return None, False
        ev = threading.Event()
        _restore_events[pid] = ev
        _handles.setdefault(pid, h)  # the person is bound from now on: the writers take the person's lock, a write is noted for the merge

    def run():
        t0, ok = time.time(), False
        try:
            ok = _restore(pid, folder, h)
        except Exception as ex:
            _count_failure("rebuilding a folder from the account", ex, quiet=True)
        finally:
            _end_restore(pid, h, folder, ok, t0)
            with _lock:
                _restore_events.pop(pid, None)
            ev.set()
            if on_done:
                on_done()
    t = threading.Thread(target=run, name="personstore-restore", daemon=True)
    with _lock:
        _threads.append(t)
    t.start()
    return ev, True


def bind(pid: str, request, folder: Path) -> None:
    """A signed-in request of this person: keep the sign-in for the thread; on the first request in this process start the rebuild of the
    folder in a thread (readings_around has already waited for it, with a limit, on the routes that read the folder). Never blocks."""
    account, token = accounts.current(request), accounts.token_of(request)
    h = _handle(account, token)
    with _lock:
        _handles[pid] = h
    _start_restore(pid, h, folder)


# ---- adopting a visitor's work
def adopt(account: dict, token, visitor_folder: Path, folder: Path) -> str:
    """Copy a visitor's folder to the account's person when the account has no work and the folder on disk is empty.
    Returns what happened: "adopted", "account has work", "folder has work", "visitor has nothing" or "no sign-in". No lock is held across a call to the store."""
    if not account or not token:
        return "no sign-in"
    pid = folder.name
    h = _handle(account, token)
    with _lock:
        _handles[pid] = h
    try:
        if accountdb.list(h, KIND):
            return "account has work"
    except Exception as ex:
        _count_failure("reading the account", ex)
        return "account unreadable"
    if not _empty(folder):
        return "folder has work"
    files = _files(visitor_folder)
    if not files:
        return "visitor has nothing"
    folder.mkdir(parents=True, exist_ok=True)
    for rel, raw in files.items():
        if not _safe(rel) or not _put_new(folder / rel, raw):
            continue  # a file the person wrote in the meantime stays
    with _lock:
        _restored.add(pid)
    try:
        _send(pid, folder)
    except Exception as ex:
        _count_failure("saving to the account", ex)  # the files are on disk; the next write sends them
    return "adopted"


# ================================================================== readings: kept in the account (kinds "reading" and "reading-picture")
# A signed-in person's reading is mirrored after it ends: "reading" = {"record": result.json, "at", "day", "score", "screen"} and
# "reading-picture" = {"jpeg": base64 of the picture, longest side at most 1600 px, a document under 350,000 bytes}. The 12 newest are
# kept. A reading that is not on disk but in the account is written back on demand, before the routes and before public.py's
# owner check, by `readings_around`, which the sign-in middleware (accounts.AccountMiddleware) calls for a signed-in request.
import asyncio
import base64
import contextvars
import io
import json
import re

KEEP = 12
DOC_MAX = 349_000   # the picture document stays under 350,000 bytes
PIC_SIDE = 1600
CURRENT: contextvars.ContextVar = contextvars.ContextVar("PERSONSTORE_CURRENT", default=None)  # the sign-in of the request in flight
_pending: dict = {}      # person -> set of reading ids to send
_rrunning: set = set()
_listed: set = set()     # persons whose list was restored in this process
_rlocks: dict = {}
_READING = re.compile(r"^/api/assessments/([A-Za-z0-9][A-Za-z0-9_-]{0,63})(/.*)?$")


def _picture_doc(raw: bytes) -> dict:
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if max(im.size) > PIC_SIDE:
        k = PIC_SIDE / max(im.size)
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    while True:
        for q in (72, 64, 56, 48, 40, 32, 24):
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=q, optimize=True)
            b64 = base64.b64encode(buf.getvalue()).decode()
            if len(json.dumps({"jpeg": b64})) <= DOC_MAX:
                return {"jpeg": b64}
        im = im.resize((max(1, round(im.width * 0.85)), max(1, round(im.height * 0.85))), Image.LANCZOS)


def _on_disk(aid: str) -> bool:
    from . import store
    d = store._dir(aid)
    return bool(d and (d / "result.json").is_file())


def _send_reading(h, aid: str) -> None:
    from . import store
    d = store._dir(aid)
    if not d or not (d / "result.json").is_file() or not (d / "picture.jpg").is_file():
        return  # gone or not complete: nothing to send
    rec = json.loads((d / "result.json").read_text())
    at = str(rec.get("at") or "")
    accountdb.put(h, "reading", aid, {"record": rec, "at": at, "day": at[:10], "saved": (d / "picture.jpg").stat().st_mtime, "score": rec.get("score"), "screen": (rec.get("screen") or {}).get("name")})
    accountdb.put(h, "reading-picture", aid, _picture_doc((d / "picture.jpg").read_bytes()))


def _prune(h) -> None:
    rows = accountdb.list(h, "reading")
    rows.sort(key=lambda r: (float((r.get("value") or {}).get("saved") or 0), r["key"]), reverse=True)  # the picture's own time: the minute of "at" is too coarse
    for r in rows[KEEP:]:
        accountdb.delete(h, "reading", r["key"])
        accountdb.delete(h, "reading-picture", r["key"])


def _rloop(pid: str, h) -> None:
    while True:
        with _lock:
            todo = sorted(_pending.get(pid, ()))
            if not todo:
                _rrunning.discard(pid)
                return
        for aid in todo:
            try:
                _send_reading(h, aid)
                _prune(h)
            except Exception as ex:  # never fails the reading; the id stays pending and goes with the next one
                _count_failure("saving a reading to the account", ex)
                with _lock:
                    _rrunning.discard(pid)
                return
            with _lock:
                _pending.get(pid, set()).discard(aid)


def reading_saved(aid: str) -> None:
    """store.save / store.save_result: a reading was written. For a signed-in request it is sent to the account in a thread."""
    h = CURRENT.get()
    if h is None:
        return  # a visitor: no call to the account store
    pid = _pid(h)
    with _lock:
        _pending.setdefault(pid, set()).add(aid)
        if pid in _rrunning:
            return
        _rrunning.add(pid)
        t = threading.Thread(target=_rloop, args=(pid, h), name="personstore-readings", daemon=True)
        _threads.append(t)
    t.start()


def reading_deleted(aid: str) -> None:
    h = CURRENT.get()
    if h is None:
        return
    pid = _pid(h)

    def go():
        with _lock:
            _pending.get(pid, set()).discard(aid)
        try:
            accountdb.delete(h, "reading", aid)
            accountdb.delete(h, "reading-picture", aid)
        except Exception as ex:
            _count_failure("deleting a reading from the account", ex)
    t = threading.Thread(target=go, name="personstore-readings", daemon=True)
    with _lock:
        _threads.append(t)
    t.start()


def _write_back(h, aid: str, v: dict, pic: dict | None) -> None:
    """The record, the picture and the small picture back in the store's folder; the reading is claimed for the account's person."""
    from PIL import Image
    from . import config, images, store
    rec = v["record"]
    with store._lock:
        d = store.root() / aid
        d.mkdir(parents=True, exist_ok=True)
        if pic and pic.get("jpeg"):
            im = Image.open(io.BytesIO(base64.b64decode(pic["jpeg"]))).convert("RGB")
            store._atomic_write(d / "picture.jpg", images.jpeg(im, config.MAX_WIDTH, 90))
            store._atomic_write(d / "small.jpg", images.jpeg(im, config.SMALL_WIDTH, 82))
        store._atomic_write(d / "result.json", json.dumps(rec, ensure_ascii=False).encode())
        rows = [r for r in store._read_index() if r["id"] != aid]
        rows.append(store.summary(rec))
        rows.sort(key=lambda r: (r.get("at") or "", r["id"]), reverse=True)
        store._atomic_write(store._index_path(), json.dumps(rows).encode())
    from . import public
    if public.enabled():
        public._claim(aid, _pid(h))


def restore_reading(h, aid: str) -> bool:
    from . import store
    if not store.ID_RE.match(aid or ""):
        return False
    with _lock:
        lk = _rlocks.setdefault(aid, threading.Lock())
    with lk:
        if _on_disk(aid):
            return True
        try:
            v = accountdb.get(h, "reading", aid)
            if not isinstance(v, dict) or not isinstance(v.get("record"), dict):
                return False
            _write_back(h, aid, v, accountdb.get(h, "reading-picture", aid))
            return True
        except Exception as ex:
            _count_failure("reading a reading from the account", ex)
            return False


def restore_all(h) -> None:
    """The list: every reading of the account that is not on disk is written back (once per person per process, again after a failure)."""
    pid = _pid(h)
    with _lock:
        if pid in _listed:
            return True
    try:
        rows = accountdb.list(h, "reading")
        pics = {r["key"]: r["value"] for r in accountdb.list(h, "reading-picture")}
        from . import store
        for r in rows:
            if store.ID_RE.match(r["key"]) and not _on_disk(r["key"]) and isinstance(r["value"], dict) and isinstance(r["value"].get("record"), dict):
                _write_back(h, r["key"], r["value"], pics.get(r["key"]))
    except Exception as ex:
        _count_failure("listing the readings of the account", ex)
        return False
    with _lock:
        _listed.add(pid)
    return True


_jobs: set = set()   # (person, what) of the jobs that run before a request: one at a time for each


def _spawn(key, fn, on_done) -> bool:
    """Run `fn` in a thread of its own (never the loop's executor), one at a time for a key. A failure pauses the person (QUICK_PAUSE or SLOW_PAUSE)."""
    with _lock:
        if key in _jobs or time.time() < _sfail.get(key[0], 0.0):
            return False
        _jobs.add(key)

    def run():
        t0, ok = time.time(), False
        try:
            ok = fn() is not False
        except Exception as ex:
            _count_failure("restoring a reading", ex, quiet=True)
        finally:
            with _lock:
                _jobs.discard(key)
                if not ok:
                    _prune_sfail()
                    _sfail[key[0]] = time.time() + (SLOW_PAUSE if time.time() - t0 >= SLOW_FAILURE else QUICK_PAUSE)
            on_done()
    t = threading.Thread(target=run, name="personstore-job", daemon=True)
    with _lock:
        _threads.append(t)
    t.start()
    return True


async def _wait_for_jobs(starters, limit: float) -> None:
    """Start the jobs (each starter takes `on_done` and returns whether it started) and wait on the loop, with no thread of the loop's
    executor, until they all end or `limit` seconds pass. The request then goes on with what the disk holds."""
    loop = asyncio.get_running_loop()
    fut = loop.create_future()
    left = [1]
    lk = threading.Lock()

    def wake():
        if not fut.done():
            fut.set_result(None)

    def one_done():
        with lk:
            left[0] -= 1
            last = left[0] == 0
        if last:
            try:
                loop.call_soon_threadsafe(wake)
            except RuntimeError:  # the loop is closed
                pass
    for st in starters:
        with lk:
            left[0] += 1
        if not st(one_done):
            one_done()
    one_done()
    try:
        await asyncio.wait_for(asyncio.shield(fut), limit)
    except asyncio.TimeoutError:
        log.warning("personstore: the work before a request of a person is slow; the request goes on with the disk and the work ends in the background")


async def readings_around(app, scope, receive, send) -> None:
    """For a signed-in request: write back what the request asks for (before public.py's owner check), and keep the sign-in for a reading saved by it.
    The folder of the person, the reading asked for and the list are rebuilt in threads of their own, all together; the request waits at most
    RESTORE_LIMIT seconds for them (ROUTE_LIMIT on a route that makes a call to the store of its own), never on a thread of the loop's executor."""
    st = scope.get("state") or {}
    account = st.get("account")
    from . import config
    if not account or config.local_mode():
        return await app(scope, receive, send)
    h = _handle(account, st.get("account_token"))
    try:
        path, method = scope.get("path", ""), scope.get("method")
        pid = person_of(account["id"])
        starters = []
        if path.startswith(_TUNE_PATHS_SIGNED_IN):
            from . import taste
            folder = taste.root() / "people" / pid
            starters.append(lambda done: _start_restore(pid, h, folder, done)[1])
        m = _READING.match(path)
        if m and not _on_disk(m.group(1)):
            starters.append(lambda done: _spawn((pid, "reading:" + m.group(1)), lambda: restore_reading(h, m.group(1)), done))
        elif path == "/api/assessments" and method == "GET" and pid not in _listed:
            starters.append(lambda done: _spawn((pid, "list"), lambda: restore_all(h), done))
        if starters:
            await _wait_for_jobs(starters, ROUTE_LIMIT if _ROUTE_CALLS_STORE.match(path) else RESTORE_LIMIT)
    except Exception as ex:
        _count_failure("restoring a reading", ex)
    tok = CURRENT.set(h)
    try:
        await app(scope, receive, send)
    finally:
        CURRENT.reset(tok)


# ================================================================== a visitor (no account): the same documents, in the visitor table
_vjobs: set = set()   # visitors whose restore is running


_TUNE_PATHS = ("/api/tune", "/api/assessments")   # a visitor's routes that read the Tune folder or a correction; the other routes (health, a reading start, ...) wait for nothing
_TUNE_PATHS_SIGNED_IN = ("/api/tune", "/api/assess")   # a signed-in person: also a reading start, which reads their weights


def _visitor_job(pid: str, path: str, method: str) -> None:
    """Worker thread: write back what the request asks for (one reading, the list) and the Tune folder (once per person per process)."""
    h = visitor_handle(pid, accountdb.VISITOR_TIMEOUT)
    try:
        m = _READING.match(path)
        if m and not _on_disk(m.group(1)):
            restore_reading(h, m.group(1))
        elif path == "/api/assessments" and method == "GET":
            restore_all(h)
        if path.startswith(_TUNE_PATHS) and pid not in _restored:
            from . import taste
            folder = taste.root() / "people" / pid
            t0 = time.time()
            ok = _restore(pid, folder, h)
            _end_restore(pid, h, folder, ok, t0)
    except Exception as ex:
        _count_failure("restoring a visitor's work", ex)
    finally:
        with _lock:
            _vjobs.discard(pid)


def _visitor_needs(pid: str, path: str, method: str) -> bool:
    m = _READING.match(path)
    if m and not _on_disk(m.group(1)):
        return True
    if path == "/api/assessments" and method == "GET" and pid not in _listed:
        return True
    return path.startswith(_TUNE_PATHS) and pid not in _restored


async def visitor_restore(pid: str, path: str, method: str, limit: float | None = None) -> None:
    """For a request of a visitor: write back what it asks for, before public.py's owner check. The work runs in a thread of its own,
    never on the event loop; the request waits at most `limit` seconds (RESTORE_LIMIT) and then goes on with what the disk holds.
    One restore per visitor runs at a time: a request that finds one running goes on at once."""
    if not _visitor_needs(pid, path, method):
        return
    with _lock:
        if pid in _vjobs:
            return
        _vjobs.add(pid)
    loop = asyncio.get_running_loop()
    fut = loop.create_future()

    def done():
        if not fut.done():
            fut.set_result(None)

    def run():
        try:
            _visitor_job(pid, path, method)
        finally:
            try:
                loop.call_soon_threadsafe(done)
            except RuntimeError:  # the loop is closed
                pass
    t = threading.Thread(target=run, name="personstore-visitor", daemon=True)
    with _lock:
        _threads.append(t)
    t.start()
    try:
        await asyncio.wait_for(asyncio.shield(fut), limit if limit is not None else RESTORE_LIMIT)
    except asyncio.TimeoutError:
        log.warning("personstore: the restore of a visitor's work is slow; the request goes on and the restore ends in the background")
