"""The functions behind both doors. The HTTP routes and the MCP tools call these and nothing else, so a person and an agent get the same result."""
from __future__ import annotations

import asyncio
import json
import shutil
import sys
import threading
import time
from pathlib import Path
from typing import Callable

from PIL import Image

from . import calllog, config, ctx, images, ports, settings, shots, store, systems
from .errors import StudioError
from .gate import Gate
from .secrets import redact

_gate: Gate | None = None
_gate_loop = None
_rules_lock = threading.Lock()
Emit = Callable[[dict], None]


def gate() -> Gate:
    global _gate, _gate_loop
    loop = asyncio.get_running_loop()
    if _gate is None or _gate_loop is not loop:  # a new loop (tests) gets a new line
        _gate, _gate_loop = Gate(config.MAX_QUEUE), loop
    return _gate


def json_default(o):
    for attr in ("item", "tolist"):  # numpy numbers and arrays
        if hasattr(o, attr):
            try:
                return getattr(o, attr)()
            except Exception:
                break
    return str(o)


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, default=json_default)


# ---------------------------------------------------------------- pictures in
def picture_from(*, data: bytes | None = None, image_base64: str | None = None, path: str | None = None, assessment_id: str | None = None) -> Image.Image:
    given = [x for x in (data, image_base64, path, assessment_id) if x]
    if not given:
        raise StudioError("Send a picture: the file itself, image_base64, a path (local mode), or assessment_id of an earlier reading.", 400)
    if len(given) > 1:
        raise StudioError("Send one picture only: the file, image_base64, path or assessment_id.", 400)
    try:
        if data:
            return images.prepare(data)
        if image_base64:
            return images.prepare(images.decode_base64(image_base64))
        if path:
            if not config.local_mode():
                raise StudioError("A path is only accepted when the studio runs on your own machine without LEAN_TOKEN. Send image_base64 instead.", 403)
            return images.prepare(images.read_path(path))
        p = store.picture_path(assessment_id)
        if not p:
            raise StudioError(f"There is no assessment '{assessment_id}'. List them with list_assessments.", 404)
        return images.prepare(p.read_bytes())
    except images.PictureError as e:
        raise StudioError(str(e), 400) from None


# ---------------------------------------------------------------- the reading
def require_key() -> None:
    """A reading with the real engine needs a key: the person's own (header or saved), the studio's, or none at all (402)."""
    if ports.status()["engine"] == "demo":
        return
    if ctx.person_key_var().get() or config.gemini_key_present():
        return
    raise StudioError("No Gemini key. Save your own key with PUT /api/key, or send it in the header X-Gemini-Key.", 402, need="key")


def check_page_width(v) -> float | None:
    if v is None or v == "":
        return None
    try:
        w = float(v)
    except (TypeError, ValueError):
        raise StudioError("page_width is the width of the page in CSS pixels when the picture was taken, for example 1440.", 400) from None
    if not 100 <= w <= 20000:
        raise StudioError("page_width must be between 100 and 20000 CSS pixels.", 400)
    return int(w) if w == int(w) else w


async def assess(image: Image.Image, *, system: str | None = None, writer: str | None = None, on_event: Emit | None = None, after: str | None = None, page_width: float | None = None) -> dict:
    """Wait for a place, read in a worker thread, store, return the Assessment. Events go to on_event as they come."""
    require_key()
    t_read = time.monotonic()
    prev = None
    if after:
        prev = store.get(after) if store.ID_RE.match(after) else None
        if prev is None:
            raise StudioError(f"There is no assessment '{after}' to follow. List them with list_assessments, or leave 'after' out.", 404)
    cfg = settings.get()
    system = system or cfg["system"]
    if not systems.exists(system):
        raise StudioError(f"There is no system '{system}'. List them with list_types or GET /api/systems.", 400)
    writer = writer if writer is not None else cfg["writer"]
    emit = on_event or (lambda e: None)
    loop = asyncio.get_running_loop()
    g = gate()
    await g.acquire(lambda place: emit({"queued": place}))
    try:
        emit({"start": True})

        def threaded(e):
            loop.call_soon_threadsafe(emit, e)

        def work():
            fn = ports.engine().assess
            extra = {}
            if page_width is not None:
                try:
                    import inspect
                    params = inspect.signature(fn).parameters
                    if "page_width" in params or any(p.kind is p.VAR_KEYWORD for p in params.values()):
                        extra["page_width"] = page_width
                except (TypeError, ValueError):
                    pass
            return fn(image, threaded, system=system, writer=writer, **extra)

        try:
            a = await asyncio.to_thread(work)
        except StudioError:
            raise
        except Exception as e:
            raise StudioError("The reading failed: " + (redact(str(e)).strip()[:300] or "the engine stopped without a reason") + ". Try again; if it repeats, check GET /api/health.", 502) from None
    finally:
        g.release()
    if not isinstance(a, dict):
        raise StudioError("The engine answered something that is not an assessment.", 502)
    a = json.loads(dumps(a))  # plain JSON from here on
    a["id"] = store.new_id(a.get("id"))
    if page_width is not None:
        a["page_width"] = page_width
    if prev is not None:
        a["after"] = {"id": prev["id"], "score": prev.get("score")}
    calllog.note(a["id"])
    store.save(a, image)
    try:  # the line of the log is a fact: whatever goes wrong in it, the reading is already stored and is returned
        from .operator_host import tall_settings
        ts = tall_settings() or {}
        shots.log_memory("reading done id=%s secs=%.1f slice_workers=%s ort_threads=%s", a["id"], time.monotonic() - t_read, ts.get("slice_workers"), ts.get("ort_threads"))
    except Exception as e:  # noqa: BLE001
        shots._log.warning("reading done (the line could not be written: %s) id=%s", type(e).__name__, a.get("id"))
    return a


async def stream_job(coro_factory: Callable[[Emit], "asyncio.Future"]):
    """Run a job and yield NDJSON lines as its events come; the last line is {"done": ...} or {"error": ...}.
    The job keeps running if the reader leaves, so its result is stored."""
    q: asyncio.Queue = asyncio.Queue()
    END = object()

    async def runner():
        try:
            res = await coro_factory(q.put_nowait)
            q.put_nowait({"done": res})
        except StudioError as e:
            q.put_nowait({"error": e.message, "status": e.status})
        except Exception as e:
            q.put_nowait({"error": "Something failed on the server: " + (redact(str(e))[:200] or type(e).__name__)})
        finally:
            q.put_nowait(END)

    task = asyncio.create_task(runner())
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)
    while True:
        ev = await q.get()
        if ev is END:
            return
        yield dumps(ev) + "\n"


_tasks: set = set()


# ---------------------------------------------------------------- the picture with its frames
def annotated(aid: str) -> bytes:
    a = store.get(aid)
    p = store.picture_path(aid)
    if not a or not p:
        raise StudioError(f"There is no assessment '{aid}'.", 404)
    return images.annotate(Image.open(p), a)


def ignore(aid: str, improvement, on: bool = True) -> dict:
    """Set a remark aside (or take it back). It stays in the result, marked ignored; its points go back to the score."""
    a = get_assessment(aid)
    im = next((i for i in a.get("improvements", []) if i.get("id") == improvement), None)
    if im is None:
        raise StudioError(f"Assessment '{aid}' has no improvement {improvement}.", 404)
    base = a.setdefault("score_base", a.get("score"))
    if on:
        im["ignored"] = True
    else:
        im.pop("ignored", None)
    if isinstance(base, (int, float)):
        back = sum(float(i.get("points") or 0) for i in a["improvements"] if i.get("ignored"))
        a["score"] = round(min(100.0, base + back), 1)
    store.save_result(a)
    calllog.note(aid)
    return a


def get_assessment(aid: str) -> dict:
    a = store.get(aid) if store.ID_RE.match(aid or "") else None
    if a is None:
        raise StudioError(f"There is no assessment '{aid}'. List them with list_assessments.", 404)
    calllog.note(aid)
    return a


# ---------------------------------------------------------------- rules
def lean_available() -> bool:
    if shutil.which("lake"):
        return True
    return (Path.home() / ".elan" / "bin" / "lake").is_file()


def _rules_guard() -> None:
    mod = ports.rules()
    if not getattr(mod, "is_demo", False) and not lean_available():
        raise StudioError("Lean is not installed on this machine, so a rule cannot be proved or saved. Install Lean (elan), or run the full image. Reading rules still works.", 503)


_rc: dict = {"stamp": None, "list": None, "subjects": None, "rules": {}, "who": None}
_rc_lock = threading.Lock()


def _rules_stamp() -> float:
    """The newest change time of the files the rules are read from: rules/, app/scenes and the generated app/data."""
    import os
    root = Path(os.environ.get("RULESVC_REPO") or config.STUDIO_DIR.parent)
    newest = _examples_stamp()
    try:
        with os.scandir(config.STUDIO_DIR / "engine" / "rules") as it:
            for e in it:
                if e.name.endswith(".py") or e.name.endswith(".json"):
                    newest = max(newest, e.stat().st_mtime)
    except OSError:
        pass
    for d in (root / "rules", root / "app" / "scenes", root / "app" / "data"):
        try:
            with os.scandir(d) as it:
                for e in it:
                    if e.name.startswith("rules") or d.name != "data":
                        newest = max(newest, e.stat().st_mtime)
        except OSError:
            continue
    return newest


def _rules_cache() -> dict:
    """The cache, emptied when a rules file changed or the rules service changed (a test, a restart)."""
    stamp, who = _rules_stamp(), (id(ports.rules()), id(ports.examples()))
    with _rc_lock:
        if _rc["stamp"] != stamp or _rc["who"] != who:
            _rc.update(stamp=stamp, who=who, list=None, subjects=None, rules={}, body=None, say=None)
        return _rc


def _examples_stamp() -> float:
    try:
        return (config.data_dir() / "examples" / "index.json").stat().st_mtime
    except OSError:
        return 0.0


def _say_map() -> dict:
    """{rule id: the one plain sentence of the rule}, from engine.rules.all_rules(); empty when the engine's rules cannot be read."""
    c = _rules_cache()
    if c.get("say") is None:
        try:
            if str(config.STUDIO_DIR) not in sys.path:
                sys.path.insert(0, str(config.STUDIO_DIR))
            from engine.rules import all_rules
            c["say"] = {rid: e["say"] for rid, e in all_rules().items() if isinstance(e, dict) and e.get("say")}
        except Exception:
            c["say"] = {}
    return c["say"]


def rule_say(rid: str, fallback: str = "") -> str:
    return _say_map().get(rid) or fallback


def rules_list() -> list:
    c = _rules_cache()
    if c["list"] is None:
        c["list"] = [{**card, "say": rule_say(card.get("id"), card.get("sentence", ""))} for card in ports.rules().list_rules()]
    return c["list"]


def rules_subjects() -> list:
    c = _rules_cache()
    if c["subjects"] is None:
        c["subjects"] = ports.rules().subjects()
    return c["subjects"]


def rules_body() -> str:
    """The answer of GET /api/rules as ready JSON text: the list is large, so it is written once and kept."""
    c = _rules_cache()
    if c.get("body") is None:
        try:
            counts = ports.examples().counts() or {}
        except Exception:
            counts = {}
        cards = []
        for card in rules_list():
            n = counts.get(card.get("id")) or {}
            cards.append({**card, "examples": {"kept": int(n.get("kept", 0)), "broken": int(n.get("broken", 0))}})
        c["body"] = dumps({"rules": cards, "subjects": rules_subjects()})
    return c["body"]


def rule_get(rid: str) -> dict:
    c = _rules_cache()
    if rid in c["rules"]:
        return c["rules"][rid]
    try:
        r = ports.rules().get_rule(rid)
    except (KeyError, FileNotFoundError, LookupError):
        raise StudioError(f"There is no rule '{rid}'. List them with list_rules.", 404) from None
    r = {**r, "say": rule_say(rid, r.get("sentence", ""))}
    c["rules"][rid] = r
    return r


def _run_rules(fn_name: str, draft: dict, emit: Emit):
    if not isinstance(draft, dict):
        raise StudioError("Send the rule draft as a JSON object.", 400)
    _rules_guard()
    # one proof build at a time: they write into a copy of lean/, and the machine is small
    with _rules_lock:
        try:
            return getattr(ports.rules(), fn_name)(draft, emit)
        except StudioError:
            raise
        except (ValueError, KeyError, TypeError) as e:
            raise StudioError("The draft is not valid: " + redact(str(e))[:300], 400) from None


async def rules_job(fn_name: str, draft: dict, emit: Emit):
    loop = asyncio.get_running_loop()
    return await asyncio.to_thread(_run_rules, fn_name, draft, lambda e: loop.call_soon_threadsafe(emit, e))


# ---------------------------------------------------------------- real examples of each rule
def rule_examples(rid: str, v: str | None = None, limit: int = 12, offset: int = 0) -> dict:
    if v not in (None, "kept", "broken"):
        raise StudioError("v is 'kept' or 'broken'.", 400)
    rule_get(rid)  # a rule that does not exist is a 404
    limit, offset = max(1, min(int(limit), 100)), max(0, int(offset))
    mod = ports.examples()
    try:
        got = mod.for_rule(rid, v, limit, offset)
        counts = (mod.counts() or {}).get(rid) or {}
    except Exception as e:
        raise StudioError("The examples could not be read: " + redact(str(e))[:200], 502) from None
    if isinstance(got, dict):
        out = {"kept": int(got.get("kept", counts.get("kept", 0))), "broken": int(got.get("broken", counts.get("broken", 0))), "items": list(got.get("items", []))}
    else:
        out = {"kept": int(counts.get("kept", 0)), "broken": int(counts.get("broken", 0)), "items": list(got or [])}
    return json.loads(dumps(out))


def rule_whatif(rid: str, value: str, n, limit=None) -> dict:
    try:
        fig = float(n)
    except (TypeError, ValueError):
        raise StudioError("n is the figure to try, a number, for example n=12.", 400) from None
    if fig != fig or fig in (float("inf"), float("-inf")):
        raise StudioError("n is the figure to try, a number, for example n=12.", 400)
    rule_get(rid)
    fn = getattr(ports.examples(), "whatif", None)
    if not callable(fn):
        raise StudioError("The what-if of examples is not available on this studio yet.", 503)
    try:
        r = fn(rid, value, fig, limit=limit)
    except KeyError:
        raise StudioError(f"The rule '{rid}' has no value '{value}' to try. Read the rule to see its values.", 404) from None
    except Exception as e:
        raise StudioError("The what-if could not be made: " + redact(str(e))[:200], 502) from None
    return json.loads(dumps(r))


def example_picture(eid: str) -> Path | None:
    """The file of an example, only when the index holds its id."""
    import re
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.\-]{0,100}", eid or "") or ".." in eid:
        return None
    base = config.data_dir() / "examples"
    try:
        idx = json.loads((base / "index.json").read_text())
    except (OSError, ValueError):
        return None
    if isinstance(idx, dict) and isinstance(idx.get("pictures"), dict):  # the index of the examples package
        ids = set(idx["pictures"])
    else:
        rows = idx.get("items", idx.get("examples", idx)) if isinstance(idx, dict) else idx
        ids = set(rows.keys()) if isinstance(rows, dict) else {(r.get("id") if isinstance(r, dict) else r) for r in rows}
    if eid not in ids:
        return None
    f = base / "pic" / f"{eid}.jpg"
    return f if f.is_file() else None


def examples_walk() -> dict:
    """The first page: library screens with their scores and changes, from data/examples/walk.json. No library: no items."""
    try:
        w = json.loads((config.data_dir() / "examples" / "walk.json").read_text())
    except (OSError, ValueError):
        return {"items": []}
    items = w.get("items", []) if isinstance(w, dict) else w
    return {"items": items if isinstance(items, list) else []}


def example_assessment(eid: str) -> dict:
    """The whole Assessment of one library screen, read only."""
    import re
    f = config.data_dir() / "examples" / "read" / f"{eid}.json"
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_\-]{0,100}", eid or "") or not f.is_file():
        raise StudioError(f"There is no library screen '{eid}'.", 404)
    try:
        raw = json.loads(f.read_text())
    except (OSError, ValueError):
        raise StudioError(f"The library screen '{eid}' cannot be read.", 502) from None
    a = raw.get("assessment", raw) if isinstance(raw, dict) else None
    if not isinstance(a, dict):
        raise StudioError(f"The library screen '{eid}' cannot be read.", 502)
    return {**a, "example": eid, "pic": f"/api/examples/{eid}.jpg", "readonly": True}


# ---------------------------------------------------------------- a rule checked while it is written
class Cancelled(BaseException):
    """Raised inside the work of a draft when its reader has left. A BaseException, so no `except Exception` of the work swallows it."""


def check_drafts(body) -> list:
    d = body.get("drafts") if isinstance(body, dict) else None
    if not isinstance(d, list) or not d or len(d) > 20 or not all(isinstance(x, dict) for x in d):
        raise StudioError("Send {\"drafts\": [...]} with 1 to 20 drafts. The first one is the rule being written.", 400)
    return d


async def stream_cancellable(work):
    """NDJSON lines of work(emit, cancel), run in a thread. When the reader leaves, the next emit raises Cancelled and the work stops.
    The last line is {"done": result}, or {"error": ...}."""
    q: asyncio.Queue = asyncio.Queue()
    END = object()
    loop = asyncio.get_running_loop()
    cancel = threading.Event()

    def emit(e):
        if cancel.is_set():
            raise Cancelled()
        loop.call_soon_threadsafe(q.put_nowait, e)

    def run():
        t0 = time.time()
        try:
            res = work(emit, cancel)
            if not cancel.is_set():
                loop.call_soon_threadsafe(q.put_nowait, {"done": res if isinstance(res, dict) else {"seconds": round(time.time() - t0, 2)}})
        except Cancelled:
            pass
        except StudioError as e:
            loop.call_soon_threadsafe(q.put_nowait, {"error": e.message, "status": e.status})
        except Exception as e:
            loop.call_soon_threadsafe(q.put_nowait, {"error": "Something failed on the server: " + (redact(str(e))[:200] or type(e).__name__)})
        finally:
            loop.call_soon_threadsafe(q.put_nowait, END)

    task = asyncio.ensure_future(asyncio.to_thread(run))
    _tasks.add(task)
    task.add_done_callback(_tasks.discard)
    try:
        while True:
            ev = await q.get()
            if ev is END:
                return
            yield dumps(ev) + "\n"
    finally:
        cancel.set()


def draft_work(body):
    drafts = check_drafts(body)

    def work(emit, cancel):
        fn = ports.draft_fn()
        try:
            import inspect
            takes_cancel = "cancel" in inspect.signature(fn).parameters
        except (TypeError, ValueError):
            takes_cancel = False
        return fn(drafts, emit, cancel=cancel) if takes_cancel else fn(drafts, emit)
    return work


# ---------------------------------------------------------------- health
def health() -> dict:
    st = ports.status()
    notes = []
    if not config.gemini_key_present():
        notes.append("No Gemini key is set. The studio runs, but the naming and the judging of rules by the model are off. Set GEMINI_API_KEY.")
    if st["engine"] == "demo":
        notes.append("The reading engine is not installed: every assessment is a fixed demo result and says demo: true.")
    if st["rules"] == "demo":
        notes.append("The rules service is not installed: check and save run in demo mode, so no proof is made and nothing is written.")
    lean = lean_available()
    if not lean:
        notes.append("Lean is not installed: rules can be read, but a rule cannot be proved or saved.")
    models = config.home() / "models" / "frames.onnx"
    if not models.is_file():
        notes.append("The frame finder file models/frames.onnx is missing.")
    from . import __version__
    return {"ok": True, "version": __version__, "engine": st["engine"], "rules": st["rules"], "lean": lean, "model_key": config.gemini_key_present(),
            "frames_model": models.is_file(), "token_required": not config.local_mode(), "locked": not config.local_mode(), "local_mode": config.local_mode(),
            "reasons": [redact(r) for r in ports.reasons()], "notes": notes}
