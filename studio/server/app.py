"""FastAPI app `server.app:app`: /api, /mcp and web/ as static files, one process."""
from __future__ import annotations

import asyncio
import base64
import contextlib
import json
import logging
import re
import sys
import threading

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import accountlayouts, accountrules, credits, public
from . import attest
from . import share
from . import accounts, teams, tokens
from . import __version__, calllog, config, corrections, ctx, images, keycheck, keys, netguard, ports, service, settings, shots, store, systems, layouts, taste
from .errors import StudioError
from .secrets import install_log_filter, redact
from .security import BodyTooLarge, SecurityMiddleware

log = logging.getLogger("server")
install_log_filter()
ctx.install()
if str(config.STUDIO_DIR) not in sys.path:
    sys.path.insert(0, str(config.STUDIO_DIR))

NDJSON = "application/x-ndjson"
TOO_BIG = "The upload is larger than 25 MB. Save the picture smaller, for example as a JPEG of 2000 pixels wide."


def _warm() -> None:
    systems.lean_types()
    try:
        service.rules_body()
    except Exception:
        pass


def build_app() -> FastAPI:
    from . import mcp as mcp_mod  # the MCP server object; its routes join this app

    mcp_server = mcp_mod.build_server()
    mcp_asgi = mcp_server.streamable_http_app()  # creates the session manager

    @contextlib.asynccontextmanager
    async def lifespan(app):
        shots.log_memory("server started")
        warm = asyncio.create_task(asyncio.to_thread(_warm))  # the first answer of /types is slow: make it before anyone asks
        async with mcp_server.session_manager.run():
            yield
        warm.cancel()

    app = FastAPI(title="Lean Design Studio", version=__version__, lifespan=lifespan, docs_url="/api/docs", openapi_url="/api/openapi.json", redoc_url=None)

    # ---- errors are plain sentences: {"error": "..."}
    @app.exception_handler(StudioError)
    async def _studio(_: Request, e: StudioError):
        return JSONResponse({"error": e.message, **({"need": e.need} if e.need else {})}, status_code=e.status)

    @app.exception_handler(BodyTooLarge)
    async def _big(_: Request, e):
        return JSONResponse({"error": TOO_BIG}, status_code=413)

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, e: StarletteHTTPException):
        msg = {404: "Nothing here. Check the address.", 405: "That method is not allowed on this address."}.get(e.status_code, str(e.detail))
        return JSONResponse({"error": msg}, status_code=e.status_code)

    @app.exception_handler(RequestValidationError)
    async def _invalid(_: Request, e: RequestValidationError):
        first = e.errors()[0] if e.errors() else {}
        where = ".".join(str(x) for x in first.get("loc", []) if x != "body")
        return JSONResponse({"error": f"The request is not valid{': ' + where if where else ''}. {first.get('msg', '')}".strip()}, status_code=422)

    @app.exception_handler(Exception)
    async def _any(_: Request, e: Exception):
        log.error("unhandled: %s", redact(repr(e)))
        return JSONResponse({"error": "Something failed on the server. Try again; GET /api/health says what is off."}, status_code=500)

    # ---- helpers
    async def json_body(request: Request) -> dict:
        try:
            body = await request.json()
        except BodyTooLarge:
            raise
        except Exception:
            raise StudioError("Send a JSON object as the body.", 400) from None
        if not isinstance(body, dict):
            raise StudioError("Send a JSON object as the body.", 400)
        return body

    async def picture_in(request: Request):
        """A picture from multipart `file`, raw body, or JSON {"image_base64"} / {"path"}. Returns a PIL image."""
        ct = (request.headers.get("content-type") or "").split(";")[0].strip().lower()
        if ct == "multipart/form-data":
            try:
                form = await request.form(max_files=1, max_fields=20)
            except BodyTooLarge:
                raise
            except Exception:
                raise StudioError("The upload could not be read. Send the screenshot in a form field named 'file'.", 400) from None
            f = form.get("file")
            if f is None or isinstance(f, str):
                raise StudioError("Send the screenshot in a form field named 'file'.", 400)
            data = await f.read(config.MAX_BYTES + 1)
            return service.picture_from(data=data), {k: v for k, v in form.items() if isinstance(v, str)}
        if ct == "application/json":
            b = await json_body(request)
            return service.picture_from(image_base64=b.get("image_base64"), path=b.get("path"), assessment_id=b.get("assessment_id")), b
        data = await request.body()
        return service.picture_from(data=data), {}

    # ---- assess
    @app.post("/api/assess")
    async def assess(request: Request, stream: int = 0, after: str | None = None, page_width: str | None = None):
        im, extra = await picture_in(request)
        pw = service.check_page_width(page_width or extra.get("page_width"))
        system = extra.get("system") or request.query_params.get("system")
        writer = extra.get("writer") or request.query_params.get("writer")
        service.require_key()  # a missing key answers 402 before any work, also for a stream
        if stream:
            async def factory(emit):
                with accountrules.limits_context(await accountrules.reading_limits(request)):  # the person's own limits, for this reading only
                    return await service.assess(im, system=system, writer=writer, on_event=emit, after=after, page_width=pw)
            return StreamingResponse(service.stream_job(factory), media_type=NDJSON, headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})
        with accountrules.limits_context(await accountrules.reading_limits(request)):
            return JSONResponse(await service.assess(im, system=system, writer=writer, after=after, page_width=pw))

    # ---- assess a site: its address in, the picture of its first screen out, then the same reading as a dropped picture
    @app.post("/api/assess/site")
    async def assess_site(request: Request, stream: int = 0):
        b = await json_body(request)
        address = b.get("address")
        ok, reason = await asyncio.to_thread(netguard.check, address)
        if not ok:
            raise StudioError(reason, 400 if reason == netguard.EMPTY else 422)
        url = netguard.normalize(address)
        system, writer = b.get("system") or request.query_params.get("system"), b.get("writer") or request.query_params.get("writer")
        service.require_key()  # a missing key answers 402 before the browser opens anything

        state = {"reading": False}
        cancel = threading.Event()
        take_extra = {}
        x = b.get("x") or request.query_params.get("x")
        if x:
            from .public import _operator_ok  # the check of the operator routes; for anyone else the parameter does not exist
            if _operator_ok(request.headers) and shots.parse_switches(x):
                take_extra["switches"] = shots.parse_switches(x)

        async def work(emit):
            loop = asyncio.get_running_loop()

            def on_step(n):
                loop.call_soon_threadsafe(emit, {"step": {"n": n, "of": len(shots.STEPS), "text": shots.STEPS[n - 1]}})

            try:
                png = await asyncio.to_thread(shots.take, url, on_step=on_step, cancel=cancel, **take_extra)
            except shots.ShotError as e:
                raise StudioError(e.message, e.status) from None
            im = service.picture_from(data=png)
            state["reading"] = True  # from here the reading runs to its end, as for a dropped picture
            emit({"picture": {"size": list(im.size), "jpeg": base64.b64encode(images.jpeg(im, 1600, 80)).decode(), "cut": bool(getattr(png, "cut", False))}})
            a = await service.assess(im, system=system, writer=writer, on_event=emit, page_width=shots.WIDTH)
            a["address"] = url  # the address the reading came from: the share of a score reads it
            if getattr(png, "cut", False):
                a["page_cut"] = shots.cut_note()
                a["page_height"] = getattr(png, "page_height", None)
            store.save_result(a)
            return a

        async def site_events():
            """The same lines as service.stream_job; a reader who leaves before the picture is there stops the work, and no reading starts."""
            q: asyncio.Queue = asyncio.Queue()
            END = object()

            async def runner():
                try:
                    q.put_nowait({"done": await work(q.put_nowait)})
                except StudioError as e:
                    q.put_nowait({"error": e.message, "status": e.status})
                except asyncio.CancelledError:
                    raise
                except Exception as e:
                    q.put_nowait({"error": "Something failed on the server: " + (redact(str(e))[:200] or type(e).__name__)})
                finally:
                    q.put_nowait(END)

            task = asyncio.create_task(runner())
            try:
                while True:
                    ev = await q.get()
                    if ev is END:
                        return
                    yield service.dumps(ev) + "\n"
            finally:
                if not state["reading"]:
                    cancel.set()
                    task.cancel()
                else:
                    service._tasks.add(task)
                    task.add_done_callback(service._tasks.discard)

        if stream:
            return StreamingResponse(site_events(), media_type=NDJSON, headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})
        return JSONResponse(await work(lambda e: None))

    from .operator_host import register as _register_operator; _register_operator(app)  # the operator's addresses about the host and its speed (server/operator_host.py)

    # ---- history
    @app.get("/api/assessments")
    async def assessments(request: Request, limit: int = 100, offset: int = 0):
        rows = await asyncio.to_thread(taste.decorate_list, store.list_all(max(1, min(limit, 1000)), max(0, offset)), taste.person_for(request))
        return {"assessments": await asyncio.to_thread(accountrules.decorate_list, request, rows)}

    @app.get("/api/assessments/{aid}")
    async def assessment(aid: str, request: Request):
        return await asyncio.to_thread(accountrules.decorate, request, taste.decorate(service.get_assessment(aid), taste.person_for(request)))

    def _pic(aid: str, small: bool):
        p = store.picture_path(aid, small)
        if not p:
            raise StudioError(f"There is no picture for '{aid}'.", 404)
        return FileResponse(p, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=3600"})

    @app.get("/api/assessments/{aid}/attest")
    async def attest_route(aid: str, request: Request):
        return await asyncio.to_thread(attest.attest, service.get_assessment(aid), taste.person_for(request))

    @app.get("/api/assessments/{aid}/picture.jpg")
    async def picture(aid: str):
        return _pic(aid, False)

    @app.get("/api/assessments/{aid}/small.jpg")
    async def small(aid: str):
        return _pic(aid, True)

    @app.get("/api/assessments/{aid}/annotated.jpg")
    async def annotated(aid: str):
        import asyncio
        return Response(await asyncio.to_thread(service.annotated, aid), media_type="image/jpeg")

    @app.delete("/api/assessments/{aid}")
    async def delete_assessment(aid: str):
        if not store.delete(aid):
            raise StudioError(f"There is no assessment '{aid}'.", 404)
        return {"deleted": aid}

    @app.post("/api/assessments/{aid}/ignore")
    async def ignore(aid: str, request: Request):
        b = await json_body(request)
        if "improvement" not in b:
            raise StudioError("Say which improvement: {\"improvement\": 3, \"on\": true}.", 400)
        return service.ignore(aid, b["improvement"], bool(b.get("on", True)))

    # ---- corrections of a reading, per person
    def corr_person(request: Request, response: Response) -> str:
        return taste.person_for(request) or taste._new_cookie(request, response)

    @app.get("/api/assessments/{aid}/corrections")
    async def corr_get(aid: str, request: Request, response: Response):
        return await asyncio.to_thread(corrections.answer, aid, corr_person(request, response))

    @app.post("/api/assessments/{aid}/corrections/faults")
    async def corr_fault(aid: str, request: Request, response: Response):
        return await asyncio.to_thread(corrections.add_fault, aid, corr_person(request, response), await json_body(request))

    @app.delete("/api/assessments/{aid}/corrections/faults/{fid}")
    async def corr_unfault(aid: str, fid: str, request: Request, response: Response):
        return await asyncio.to_thread(corrections.remove_fault, aid, corr_person(request, response), fid)

    @app.put("/api/assessments/{aid}/corrections/verdicts/{change}")
    async def corr_verdict(aid: str, change: str, request: Request, response: Response):
        return await asyncio.to_thread(corrections.set_verdict, aid, corr_person(request, response), change, await json_body(request))

    @app.put("/api/assessments/{aid}/corrections/score")
    async def corr_score(aid: str, request: Request, response: Response):
        return await asyncio.to_thread(corrections.set_score, aid, corr_person(request, response), await json_body(request))

    @app.get("/api/feedback")
    async def feedback():
        return await asyncio.to_thread(corrections.export)

    @app.post("/api/assessments/{aid}/corrections/propose")
    async def corr_propose(aid: str, request: Request, response: Response):
        return await asyncio.to_thread(corrections.propose, aid, corr_person(request, response), await json_body(request), dict(request.headers), request.scope)

    @app.post("/api/assessments/{aid}/corrections/price")
    async def corr_price(aid: str, request: Request):
        return await asyncio.to_thread(corrections.price, aid, await json_body(request))

    # ---- rules
    def nd(factory):
        return StreamingResponse(service.stream_job(factory), media_type=NDJSON, headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})

    @app.get("/api/rules")
    async def rules(request: Request):
        if accountrules.signed(request):  # a signed-in person: the studio's list with their own copies on it
            return JSONResponse(await asyncio.to_thread(accountrules.list_body, request))
        return Response(await asyncio.to_thread(service.rules_body), media_type="application/json")

    @app.get("/api/rules/variables")
    async def rule_variables():
        import rulesvc
        return {"variables": await asyncio.to_thread(rulesvc.variables)}

    @app.get("/api/rules/{rid}")
    async def rule(rid: str, request: Request):
        if accountrules.signed(request):
            return await asyncio.to_thread(accountrules.get_rule, request, rid)
        return service.rule_get(rid)

    def shaped(body: dict, rid: str | None, new: bool):
        """One draft: its id is set by the route. {"drafts": [...]}: the first one is the rule being written, the others come as they are."""
        if "drafts" in body:
            ds = service.check_drafts(body)
            ds[0] = {**ds[0], "id": None if new else rid}
            return {**body, "drafts": ds}
        return {**body, "id": None if new else rid}

    @app.post("/api/rules/check")
    async def rules_check(request: Request):
        draft = await json_body(request)
        if accountrules.signed(request):  # no Lean for a copy: the fast check of the page, one sentence for what needs the proof tool
            rid = (draft.get("drafts") or [{}])[0].get("id") if isinstance(draft.get("drafts"), list) and draft["drafts"] and isinstance(draft["drafts"][0], dict) else draft.get("id")
            copy = await asyncio.to_thread(accountrules.prepare, request, rid, draft) if rid else None
            return nd(lambda emit: accountrules.check_job(request, rid, copy, emit))
        if "drafts" in draft:
            service.check_drafts(draft)
        return nd(lambda emit: service.rules_job("check", draft, emit))

    @app.post("/api/rules/draft")
    async def rules_draft(request: Request):
        work = service.draft_work(await json_body(request))
        return StreamingResponse(service.stream_cancellable(work), media_type=NDJSON, headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})

    @app.post("/api/rules")
    async def rules_add(request: Request):
        if accountrules.signed(request):  # a rule of the person's own, kept in their account
            rid, mine = await asyncio.to_thread(accountrules.prepare_new, request, await json_body(request))
            return nd(lambda emit: accountrules.add_job(request, rid, mine, emit))
        draft = shaped(await json_body(request), None, True)
        return nd(lambda emit: service.rules_job("save", draft, emit))

    @app.put("/api/rules/{rid}")
    async def rules_put(rid: str, request: Request):
        if accountrules.signed(request):  # a copy of the rule in the person's account: the studio's rule source is not written
            copy = await asyncio.to_thread(accountrules.prepare, request, rid, await json_body(request))
            return nd(lambda emit: accountrules.save_job(request, rid, copy, emit))
        draft = shaped(await json_body(request), rid, False)
        service.rule_get(rid)  # a rule that does not exist is a 404, not a new rule
        return nd(lambda emit: service.rules_job("save", draft, emit))

    @app.delete("/api/rules/{rid}")
    async def rules_use_studios(rid: str, request: Request):
        """"Use the studio's rule": removes the person's copy. Without an account there is no copy."""
        accounts.need(request)
        return await accountrules.remove(request, rid)

    @app.get("/api/rules/{rid}/examples")
    async def rule_examples(rid: str, v: str | None = None, limit: int = 12, offset: int = 0):
        return await asyncio.to_thread(service.rule_examples, rid, v, limit, offset)

    @app.get("/api/rules/{rid}/examples/whatif")
    async def rule_whatif(rid: str, value: str, n: str, limit: int | None = None):
        return await asyncio.to_thread(service.rule_whatif, rid, value, n, max(1, min(limit, 200)) if limit else None)

    @app.get("/api/examples/walk")
    async def examples_walk():
        return service.examples_walk()

    @app.get("/api/examples/{eid}.jpg")
    async def example_picture(eid: str):
        f = service.example_picture(eid)
        if f is None:
            raise StudioError("There is no such example picture.", 404)
        return FileResponse(f, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=86400"})  # a picture of the library never changes

    @app.get("/api/examples/{eid}")
    async def example_assessment(eid: str):
        return await asyncio.to_thread(service.example_assessment, eid)

    # ---- real screens that use a layout
    @app.get("/api/layouts/{tid}/screens")
    async def layout_screens(tid: str, limit: int = 12, offset: int = 0):
        return await asyncio.to_thread(layouts.examples, tid, limit, offset)

    @app.get("/api/layouts/pictures/{pid}.jpg")
    async def layout_picture(pid: str):
        b = await asyncio.to_thread(layouts.picture, pid)
        if b is None:
            raise StudioError("There is no such library picture.", 404)
        return Response(b, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=86400"})

    # ---- systems and types
    @app.get("/api/systems")
    async def systems_list(request: Request):
        if accountlayouts.signed(request):
            return await asyncio.to_thread(accountlayouts.list_systems, request)
        return {"systems": systems.list_systems()}

    @app.post("/api/systems", status_code=201)
    async def systems_add(request: Request):
        b = await json_body(request)
        if accountlayouts.signed(request):
            return await asyncio.to_thread(accountlayouts.create_system, request, b)
        return systems.create_system(b.get("name"), b.get("slug"), b.get("extends"))

    @app.get("/api/systems/{slug}")
    async def system_one(slug: str, request: Request):
        if accountlayouts.signed(request):
            return await asyncio.to_thread(accountlayouts.system_one, request, slug)
        if not systems.exists(slug):
            raise StudioError(f"There is no system '{slug}'.", 404)
        return systems.system_info(slug)

    @app.get("/api/systems/{slug}/types")
    async def types_list(request: Request, slug: str, level: str | None = None, q: str | None = None, offset: int = 0, limit: int | None = None):
        if accountlayouts.signed(request):
            return await asyncio.to_thread(accountlayouts.list_types, request, slug, level, q, max(0, offset), max(1, min(limit, 2000)) if limit else None)
        if not systems.exists(slug):
            raise StudioError(f"There is no system '{slug}'.", 404)
        return systems.list_types(slug, level, q, max(0, offset), max(1, min(limit, 2000)) if limit else None)

    @app.post("/api/systems/{slug}/types", status_code=201)
    async def types_add(slug: str, request: Request):
        if accountlayouts.signed(request):
            return await asyncio.to_thread(accountlayouts.add_type, request, slug, await json_body(request))
        return systems.add_type(slug, await json_body(request))

    @app.put("/api/systems/{slug}/types/{tid}")
    async def types_put(slug: str, tid: str, request: Request):
        if accountlayouts.signed(request):
            return await asyncio.to_thread(accountlayouts.update_type, request, slug, tid, await json_body(request))
        return systems.update_type(slug, tid, await json_body(request))

    @app.delete("/api/systems/{slug}/types/{tid}")
    async def types_del(slug: str, tid: str, request: Request):
        if accountlayouts.signed(request):
            return await asyncio.to_thread(accountlayouts.delete_type, request, slug, tid)
        systems.delete_type(slug, tid)
        return {"deleted": tid}

    # ---- layout
    @app.post("/api/layout/draw")
    async def layout_draw(request: Request):
        b = await json_body(request)
        r = systems.draw_line(b.get("line"), b.get("width", 320))
        return r if isinstance(r, dict) else {"svg": r}

    @app.get("/api/layout/draw.svg")
    async def layout_draw_svg(line: str, width: int = 320):
        r = systems.draw_line(line, width)
        if isinstance(r, dict):
            raise StudioError(r["error"], 400)
        return Response(r, media_type="image/svg+xml", headers={"Cache-Control": "private, max-age=3600"})

    @app.post("/api/layout/read")
    async def layout_read(request: Request, level: str = "organism"):
        import asyncio
        im, extra = await picture_in(request)
        service.require_key()
        lvl = extra.get("level") or level
        if lvl not in systems.LEVELS:
            raise StudioError(f"The level must be one of: {', '.join(systems.LEVELS)}.", 400)
        try:
            return await asyncio.to_thread(ports.engine().read_layout, im, lvl)
        except Exception as e:
            raise StudioError("The layout could not be read: " + (redact(str(e))[:300] or "the engine stopped"), 502) from None

    # ---- each person's own Gemini key
    def person_of(request: Request):
        who = accounts.current(request)
        if who:  # signed in (page or token): the key belongs to the account, so every call with the person's token finds it
            return keys.for_account(who["id"])
        return keys.person_id(keys.parse_cookies(request.headers.get("cookie", "")))

    def key_state(pid):
        return {"own": keys.read(pid) is not None, "studio": config.gemini_key_present(), "since": keys.since(pid)}

    @app.get("/api/key")
    async def key_get(request: Request):
        return key_state(person_of(request))

    @app.put("/api/key")
    async def key_put(request: Request):
        b = await json_body(request)
        key = keys.valid_shape(b.get("key"))
        var = ctx.person_key_var()
        tok = var.set(key)  # while it is tried, any text that leaves the server is cleaned of this exact value
        try:
            await asyncio.to_thread(keycheck.check, key)
        finally:
            var.reset(tok)
        pid, fresh = person_of(request), None
        if pid is None:  # a shared server: this browser gets its own cookie
            fresh = keys.new_cookie_value()
            import hashlib
            pid = hashlib.sha256(fresh.encode()).hexdigest()
        keys.save(pid, key)
        r = JSONResponse(key_state(pid))
        if fresh:
            r.set_cookie(keys.COOKIE, fresh, httponly=True, samesite="strict", secure=request.url.scheme == "https", path="/", max_age=365 * 24 * 3600)
        return r

    @app.delete("/api/key")
    async def key_delete(request: Request):
        pid = person_of(request)
        keys.delete(pid)
        return key_state(pid)

    # ---- Tune: picks, ranking and each person's weights (a small app at /api/tune)
    taste.mount(app)
    accounts.mount(app)  # /api/account: sign up, sign in, sign out, who
    credits.mount(app)  # /api/credits: the balance, the packs, buying through Stripe at cost
    tokens.mount(app)  # /api/account/tokens: client tokens for MCP and the API
    teams.mount(app)  # /api/teams: teams, invite links, the active space

    # ---- health and settings
    @app.get("/api/health")
    async def health():
        return service.health()

    @app.get("/api/settings")
    async def get_settings():
        return settings.get()

    @app.put("/api/settings")
    async def put_settings(request: Request):
        return settings.put(await json_body(request))

    # ---- who may look, and who called
    from .security import session_value

    @app.post("/api/session")
    async def session_open(request: Request):
        tok = config.token()
        if tok is None:
            return {"ok": True, "locked": False}
        b = await json_body(request)
        import hmac
        if not hmac.compare_digest(str(b.get("token", "")).encode(), tok.encode()):
            import asyncio
            await asyncio.sleep(0.5)  # slows a guess
            raise StudioError("That token is not right.", 401)
        r = JSONResponse({"ok": True, "locked": True})
        r.set_cookie("lean_session", session_value(tok), httponly=True, samesite="strict", secure=request.url.scheme == "https", path="/", max_age=30 * 24 * 3600)
        return r

    @app.get("/api/session")
    async def session_get():
        return {"ok": True, "locked": config.token() is not None}  # reached only when allowed in

    @app.delete("/api/session")
    async def session_close():
        r = JSONResponse({"ok": True})
        r.delete_cookie("lean_session", path="/")
        return r

    @app.get("/api/log")
    async def calls_log(after: int = 0):
        return {"n": calllog.latest(), "calls": calllog.since(after, 50)}

    # ---- the rule animations
    scenes = config.scenes_dir()

    @app.get("/scenes/index.json")
    async def scenes_index():
        names = sorted(p.stem for p in scenes.glob("*.js")) if scenes.is_dir() else []
        return JSONResponse(names, headers={"Cache-Control": "no-cache"})

    if scenes.is_dir():
        app.mount("/scenes", StaticFiles(directory=scenes), name="scenes")

    share.mount(app)  # the share of a site score on X: /api/assessments/{aid}/share and the public /s/<slug>

    # ---- MCP: the routes of the MCP app join this app, the session manager runs in the lifespan
    for r in mcp_asgi.routes:
        app.router.routes.append(r)

    # ---- the documentation, as plain text for agents
    docs = config.STUDIO_DIR / "web" / "docs"

    def _index() -> dict:
        try:
            return json.loads((docs / "index.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {"groups": []}

    @app.get("/llms.txt")
    async def llms(request: Request):
        base = str(request.base_url).rstrip("/")
        out = ["# Lean Design Studio", "", "> Judge a screenshot of a screen against the Lean design rules, over HTTP or MCP. Each page below is plain Markdown.", ""]
        for g in _index().get("groups", []):
            out += [f"## {g['name']}", ""]
            out += [f"- [{p['title']}]({base}/docs/{p['id']}.md): {p.get('line', '')}" for p in g.get("pages", [])]
            out.append("")
        return PlainTextResponse("\n".join(out), headers={"Cache-Control": "no-cache"})

    @app.get("/docs/{pid}.md")
    async def doc_page(pid: str):
        f = docs / f"{pid}.md"
        if not re.fullmatch(r"[a-z0-9-]+", pid) or not f.is_file():
            raise StudioError(f"There is no documentation page '{pid}'. The list is at /llms.txt.", 404)
        return PlainTextResponse(f.read_text(encoding="utf-8"), headers={"Cache-Control": "no-cache"})

    # ---- the screens
    web = config.STUDIO_DIR / "web"
    if web.is_dir():
        class RevalidatedFiles(StaticFiles):
            """The page files change while the studio runs: the browser asks each time and gets 304 when nothing changed."""
            async def get_response(self, path, scope):
                r = await super().get_response(path, scope)
                if r.status_code in (200, 304):
                    r.headers["Cache-Control"] = "no-cache"
                return r

        app.mount("/", RevalidatedFiles(directory=web, html=True), name="web")
    else:
        @app.get("/")
        async def root():
            return {"studio": "Lean Design Studio", "screens": "The folder studio/web is not there yet.", "api": "/api/docs", "mcp": "/mcp"}

    public.install()  # STUDIO_PUBLIC=1: read-only for visitors, readings per person, free readings and limits; off, it changes nothing
    app.add_middleware(public.PublicMiddleware)
    credits.install()  # a signed-in person's credits admit a reading after the free ones
    app.add_middleware(credits.CreditsMiddleware)
    app.add_middleware(accounts.AccountMiddleware)  # request.state.account; with no NEON_AUTH_BASE_URL it does nothing
    app.add_middleware(SecurityMiddleware)
    return app


app = build_app()
