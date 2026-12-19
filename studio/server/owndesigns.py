"""A signed-in person's own designs in Tune.

A person adds a picture; the engine reads it once (it counts as one reading of that person: their own key, else a free reading, else credits);
the picture and the reading are kept in their ACCOUNT, in two kinds (see accountdb.py):
  "design"          key = "own-<8 hex>", value = {"name", "day", "size": [w, h], "reading": {"score", "verdicts", "marks"}}
  "design-picture"  key = the same id,   value = {"jpeg": base64}   (the whole document stays under 300,000 bytes)
At most MAX_DESIGNS per account. With at least 2 designs the person's Tune gets one more set, "Your designs": taste.pool(pid) and
taste.readings(pid) add it for that person only. Nothing enters the seed, the library pool, another account or a shared file.

Routes (in the Tune app of taste.py; a signed-in person; a visitor gets 401 "Sign in to do this." on a write, and a list that says to sign in):
  GET    /api/tune/designs         {"designs": [...], "count", "max", "signed_in"}
  POST   /api/tune/designs         one picture (form field "file", at most 5 MB); one reading
  DELETE /api/tune/designs/{id}    the design and its picture
public.py counts POST /api/tune/designs among the reading paths, so the person's key, the free readings, the limits and the credits apply.
"""
import asyncio
import base64
import io
import json
import logging
import re
import threading
import time
import uuid

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from PIL import Image

from . import accountdb, accounts, ports, service, settings
from .errors import StudioError

log = logging.getLogger("studio.owndesigns")

KIND, KIND_PIC = "design", "design-picture"
MAX_DESIGNS = 24
MAX_UPLOAD = 5_000_000
MAX_WIDTH = 1700
DOC_MAX = 299_000          # the picture document (its JSON text) stays under 300,000 bytes
SET_ID, SET_NAME = "your-designs", "Your designs"
ID_RE = re.compile(r"^own-[a-f0-9]{8}$")
TOO_MANY = f"You have {MAX_DESIGNS} designs, the most there is. Remove one to add another."
BIG = "The picture is larger than 5 MB. Save it smaller, for example as a JPEG of 1700 pixels wide."
SIGN_IN = "Sign in to add your own designs."

_lock = threading.RLock()
_state: dict = {}   # person -> {"loaded": bool, "retry": float, "designs": {id: value}}


def reset() -> None:
    with _lock:
        _state.clear()


def _st(pid: str) -> dict:
    return _state.setdefault(pid, {"loaded": False, "retry": 0.0, "designs": {}})


def _fill(pid: str, rows) -> None:
    with _lock:
        st = _st(pid)
        st["designs"] = {r["key"]: r["value"] for r in rows if ID_RE.match(r["key"]) and isinstance(r.get("value"), dict) and r["value"].get("reading")}
        st["loaded"] = True


def _ensure(pid: str) -> dict:
    """The person's designs, read from the account once per process through the sign-in kept by personstore.bind. A failure is logged and tried again in 30 seconds."""
    from . import personstore
    with _lock:
        st = _st(pid)
        if st["loaded"] or time.time() < st["retry"]:
            return st["designs"]
        h = personstore._handles.get(pid)
    if h is None:
        return st["designs"]
    try:
        _fill(pid, accountdb.list(h, KIND))
    except Exception as e:
        log.warning("own designs: the account could not be read (%s)", type(e).__name__)
        with _lock:
            st["retry"] = time.time() + 30
    return st["designs"]


def mine(pid: str | None) -> dict:
    """{id: value} of this person's designs when they hold at least 2 (the set exists), else {}."""
    if not pid:
        return {}
    d = _ensure(pid)
    return dict(d) if len(d) >= 2 else {}


def merge_pool(pid: str | None, p: dict) -> dict:
    """taste.pool for this person: the set "Your designs" is added when they hold at least 2 designs."""
    own = mine(pid)
    if not own:
        return p
    designs = dict(p["designs"])
    ids = []
    for i, v in own.items():
        w, h = (v.get("size") or [0, 0])[:2]
        designs[i] = {"id": i, "set": SET_ID, "picture": "", "size": [w, h], "source": SET_NAME, "own": True}
        ids.append(i)
    sets = list(p["sets"])
    openn = [s for s in sets if not s["closed"]]
    shut = [s for s in sets if s["closed"]]
    return {"designs": designs, "by_set": {**p["by_set"], SET_ID: ids},
            "sets": openn + [{"id": SET_ID, "name": SET_NAME, "count": len(ids), "closed": False}] + shut}


def merge_readings(pid: str | None, r: dict) -> dict:
    own = mine(pid)
    return r if not own else {**r, **{i: v["reading"] for i, v in own.items()}}


def picture(pid: str | None, did: str, request=None):
    """The JPEG bytes of one of this person's designs, or None (another account's id, a visitor, a deleted design)."""
    if not pid or not ID_RE.match(did) or did not in _ensure(pid):
        return None
    h = request
    if h is None:
        from . import personstore
        h = personstore._handles.get(pid)
    try:
        doc = accountdb.get(h, KIND_PIC, did)
    except Exception as e:
        log.warning("own designs: a picture could not be read (%s)", type(e).__name__)
        return None
    try:
        return base64.b64decode((doc or {}).get("jpeg") or "")
    except ValueError:
        return None


# ---------------------------------------------------------------- the picture
def encode(im: Image.Image) -> tuple[bytes, dict, tuple]:
    """The picture scaled to at most MAX_WIDTH wide, as a JPEG whose document is under DOC_MAX bytes. Returns (jpeg, document, size)."""
    im = im.convert("RGB")
    if im.width > MAX_WIDTH:
        im = im.resize((MAX_WIDTH, max(1, round(im.height * MAX_WIDTH / im.width))), Image.LANCZOS)
    while True:
        for q in (82, 72, 62, 52, 42, 32):
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=q, optimize=True)
            doc = {"jpeg": base64.b64encode(buf.getvalue()).decode()}
            if len(json.dumps(doc)) <= DOC_MAX:
                return buf.getvalue(), doc, im.size
        im = im.resize((max(1, round(im.width * 0.85)), max(1, round(im.height * 0.85))), Image.LANCZOS)


async def _read(request, im: Image.Image) -> dict:
    """One reading of the picture by the engine, as any reading is (a place in line, a worker thread, the person's own limits)."""
    from . import accountrules
    service.require_key()
    cfg = settings.get()
    g = service.gate()
    await g.acquire(lambda place: None)
    try:
        def work():
            return ports.engine().assess(im, lambda e: None, system=cfg["system"], writer=cfg["writer"])
        with accountrules.limits_context(await accountrules.reading_limits(request)):
            a = await asyncio.to_thread(work)
    except StudioError:
        raise
    except Exception as e:
        from .secrets import redact
        raise StudioError("The reading failed: " + (redact(str(e)).strip()[:300] or "the engine stopped without a reason") + ". Try again.", 502) from None
    finally:
        g.release()
    if not isinstance(a, dict) or a.get("score") is None or not isinstance(a.get("verdicts"), dict):
        raise StudioError("The engine did not give a reading of this picture.", 502)
    return a


def _listing(rows) -> list[dict]:
    out = []
    for r in rows:
        v = r["value"]
        out.append({"id": r["key"], "name": v.get("name") or "Design", "day": v.get("day"), "size": v.get("size"), "pic": f"/api/tune/pic/{r['key']}"})
    return out


def _answer(rows) -> dict:
    d = _listing(rows)
    return {"designs": d, "count": len(d), "max": MAX_DESIGNS, "signed_in": True, "set": len(d) >= 2}


def _fail(e: Exception) -> JSONResponse:
    sentence, status = getattr(e, "sentence", None), getattr(e, "status", None)
    if sentence:
        return JSONResponse({"error": sentence}, status_code=status or 502)
    if isinstance(e, StudioError):
        return JSONResponse({"error": e.message}, status_code=e.status)
    log.error("own designs: %s", type(e).__name__)
    return JSONResponse({"error": "Something failed on the server. Try again."}, status_code=500)


def _pid(request) -> str:
    from . import personstore
    return personstore.person_of(accounts.need(request)["id"])


def _name(filename: str | None, n: int) -> str:
    stem = re.sub(r"\.[A-Za-z0-9]{1,5}$", "", (filename or "").strip())
    stem = re.sub(r"[^\w .,'()&+-]", "", stem).strip()[:40]
    return stem or f"Design {n}"


router = APIRouter()


@router.get("/designs")
async def list_designs(request: Request):
    if accounts.current(request) is None:
        return {"designs": [], "count": 0, "max": MAX_DESIGNS, "signed_in": False, "set": False, "message": SIGN_IN}
    try:
        rows = await asyncio.to_thread(accountdb.list, request, KIND)
    except Exception as e:
        return _fail(e)
    rows = [r for r in rows if ID_RE.match(r["key"]) and isinstance(r.get("value"), dict)]
    _fill(_pid(request), rows)
    return _answer(rows)


@router.post("/designs")
async def add_design(request: Request):
    try:
        pid = _pid(request)
        try:
            form = await request.form(max_files=1, max_fields=5)
        except Exception:
            raise StudioError("The upload could not be read. Send the picture in a form field named 'file'.", 400) from None
        f = form.get("file")
        if f is None or isinstance(f, str):
            raise StudioError("Send the picture in a form field named 'file'.", 400)
        data = await f.read(MAX_UPLOAD + 1)
        if len(data) > MAX_UPLOAD:
            raise StudioError(BIG, 413)
        im = service.picture_from(data=data)  # the checks of the reading route: a file that is no picture is refused here
        rows = [r for r in await asyncio.to_thread(accountdb.list, request, KIND) if ID_RE.match(r["key"])]
        if len(rows) >= MAX_DESIGNS:
            raise StudioError(TOO_MANY, 409)
        jpeg, doc, size = encode(im)
        scaled = Image.open(io.BytesIO(jpeg))
        a = await _read(request, scaled)
        did = "own-" + uuid.uuid4().hex[:8]
        reading = {"score": a["score"], "verdicts": {k: {"v": v.get("v"), "p": v.get("p")} for k, v in a["verdicts"].items() if isinstance(v, dict)}, "marks": a.get("marks") or {}}
        value = {"name": _name(getattr(f, "filename", None), len(rows) + 1), "day": time.strftime("%Y-%m-%d"), "size": [size[0], size[1]], "reading": reading}
        await asyncio.to_thread(accountdb.put, request, KIND_PIC, did, doc)
        try:
            await asyncio.to_thread(accountdb.put, request, KIND, did, value)
        except Exception:
            await asyncio.to_thread(accountdb.delete, request, KIND_PIC, did)  # a picture with no design is never left
            raise
        rows = rows + [{"key": did, "value": value}]
        _fill(pid, rows)
        return {**_answer(rows), "id": did, "cost": a.get("cost") or 0}
    except Exception as e:
        return _fail(e)


@router.delete("/designs/{did}")
async def delete_design(did: str, request: Request):
    try:
        pid = _pid(request)
        if not ID_RE.match(did) or await asyncio.to_thread(accountdb.get, request, KIND, did) is None:
            raise StudioError(f"There is no design '{did}' in your account.", 404)
        await asyncio.to_thread(accountdb.delete, request, KIND, did)
        await asyncio.to_thread(accountdb.delete, request, KIND_PIC, did)
        _fill(pid, [r for r in await asyncio.to_thread(accountdb.list, request, KIND) if ID_RE.match(r["key"])])
        return {"deleted": did}
    except Exception as e:
        return _fail(e)


def routes(app) -> None:
    """Called by taste.build_app: the three routes live in the Tune app (mounted at /api/tune), so they are /api/tune/designs and /api/tune/designs/{id}."""
    app.include_router(router)
