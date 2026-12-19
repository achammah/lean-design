"""The MCP server: the same functions as the screen (server/service.py), as tools for an agent.

In the web server it is mounted at /mcp (streamable HTTP). On its own: `python -m server.mcp` (stdio).
"""
from __future__ import annotations

import asyncio
import base64
from typing import Any

from mcp.server.fastmcp import Context, FastMCP
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import CallToolResult, ImageContent, TextContent

from . import accountlayouts, accountrules, accounts, calllog, config, ctx, keys, public, service, store, systems
from .errors import StudioError
from .secrets import redact

INSTRUCTIONS = """Lean Design Studio judges a screenshot of a screen against the Lean design rules.
1. Call assess_screen with the screenshot (image_base64, or path when the studio runs on your machine). You get a score 0-100, every frame found, and a complete ranked list of improvements.
2. Each improvement says what is seen, the one change to make, the rules it serves, and where (boxes as shares 0-1 of the picture).
3. Fix the improvements in order: "first", then "then", then "detail". One change at a time is fine; do not skip the first ones.
4. Render the screen again, call assess_screen with the new screenshot, and compare the score and the tally with the last call.
5. Stop when the score stops rising or the "first" and "then" improvements are gone. Never say it is fixed without a second assess_screen.
6. To read a rule in full use get_rule; to teach the studio a new layout use draw_layout then add_type."""


NOT_OPEN = "This tool is not open online yet."


def _request(ctx_):
    try:
        return ctx_.request_context.request if ctx_ is not None else None
    except Exception:
        return None


def _account_request(ctx_):
    """The HTTP request of this call when a signed-in person made it (a client token, server/tokens.py), else None."""
    req = _request(ctx_)
    return req if req is not None and accounts.current(req) is not None else None


def _closed_here(ctx_) -> bool:
    """Online (STUDIO_PUBLIC=1) a tool that writes works only for a person's account; a call with no account is refused."""
    return public.enabled() and _account_request(ctx_) is None


def _key_of(ctx_) -> str | None:
    """The key of this MCP call: the header of its HTTP request, then the key saved for the person's account, else (stdio, your own machine) the saved key."""
    req = _request(ctx_)
    headers = {k.lower(): v for k, v in req.headers.items()} if req is not None and hasattr(req, "headers") else {}
    acc = accounts.current(req) if req is not None else None
    if acc:
        return (headers.get(keys.HEADER) or "").strip() or keys.read(keys.for_account(acc["id"]))
    return keys.resolve(headers)


class _acting:
    """For a call of a signed-in person: the readings they see are theirs (public.VIEWER), and a reading is admitted
    against their free count and the limits of their address, as a visitor's is. Does nothing for any other call."""

    def __init__(self, ctx_, own_key):
        self.req, self.own, self.v, self.adm = _account_request(ctx_), own_key, None, None

    def __enter__(self):
        if self.req is not None:
            self.v = public.VIEWER.set(keys.for_account(accounts.current(self.req)["id"]))
        return self

    def admit(self):
        if self.req is not None and public.enabled():
            h = {k.lower(): v for k, v in self.req.headers.items()}
            pid = keys.for_account(accounts.current(self.req)["id"])
            self.adm = public.admit_reading(pid, public.caller_address(self.req.scope, h), bool(self.own))

    def failed(self):
        if self.adm:
            public.give_back(self.adm)
            self.adm = None

    def __exit__(self, *a):
        if self.v is not None:
            public.VIEWER.reset(self.v)


def _err(message: str) -> CallToolResult:
    return CallToolResult(isError=True, content=[TextContent(type="text", text=redact(message))])


def digest(a: dict) -> str:
    t = a.get("tally", {})
    lines = [f"Score {a.get('score')}/100 on {a.get('screen', {}).get('name')} ({a.get('device')}), assessment {a['id']}"
             + (" [DEMO result: the real engine is not installed]" if a.get("demo") else ""),
             "Marks: " + ", ".join(f"{k} {v['v']}/{v['of']} ({v['word']})" for k, v in a.get("marks", {}).items()),
             f"Rules: {t.get('broken', 0)} broken, {t.get('partly', 0)} partly kept, {t.get('kept', 0)} kept, {t.get('not_visible', 0)} not visible.",
             f"{len(a.get('improvements', []))} improvements, in the order to do them. The full result, with all frames and verdicts, is in the structured content."]
    ign = [im for im in a.get("improvements", []) if im.get("ignored")]
    if a.get("after"):
        lines.insert(1, f"Follows {a['after']['id']} (score {a['after']['score']}): now {a.get('score')}.")
    if ign:
        lines.append(f"{len(ign)} remark(s) were set aside by the person and are marked ignored; their points are already back in the score. Do not work on them: " + ", ".join(str(i["id"]) for i in ign) + ".")
    for im in a.get("improvements", []):
        if im.get("ignored"):
            continue
        rule = im.get("rule") if isinstance(im.get("rule"), dict) else {"id": (im.get("rules") or [""])[0], "say": ""}
        lines.append(f"{im['rank']}. [{im['level']}] {im.get('name') or im.get('title')} (+{im.get('points', 0)} points)")
        lines.append(f"   rule: {rule.get('id')}" + (f", {rule.get('say')}" if rule.get("say") else ""))
        for label, key in (("now", "now"), ("do", "do"), ("done", "done"), ("why", "why")):
            if im.get(key):
                lines.append(f"   {label}: {im[key]}")
        lines.append(f"   places: {im.get('where')} frames: {im.get('frames')}")
    lines.append("Next: apply these changes, render the screen again, call assess_screen with the new screenshot and compare the score.")
    return "\n".join(lines)


async def _result(a: dict, with_picture: bool) -> CallToolResult:
    content = [TextContent(type="text", text=digest(a))]
    if with_picture:
        jpg = await asyncio.to_thread(service.annotated, a["id"])
        content.append(ImageContent(type="image", data=base64.b64encode(jpg).decode(), mimeType="image/jpeg"))
    return CallToolResult(content=content, structuredContent=a)


def build_server() -> FastMCP:
    m = FastMCP("lean-design", instructions=INSTRUCTIONS, streamable_http_path="/mcp", stateless_http=True,
                transport_security=TransportSecuritySettings(enable_dns_rebinding_protection=False))  # Host and Origin are checked in server/security.py

    @m.tool()
    @calllog.timed_mcp('assess_screen')
    async def assess_screen(image_base64: str | None = None, path: str | None = None, assessment_id: str | None = None,
                            system: str | None = None, with_picture: bool = False, after: str | None = None, page_width: float | None = None, ctx_: Context = None) -> CallToolResult:
        """Judge one screenshot of a screen against the Lean design rules and get back what to fix. Call this whenever you have drawn or changed a screen and want to know what holds it back, and again after every fix.
        Give exactly one of: image_base64 (the PNG or JPEG bytes as base64; works everywhere), path (the full path of a screenshot on the machine where the studio runs; only when it runs locally without a token), or assessment_id (read an earlier picture again from the studio's history).
        It takes 10 to 40 seconds. It returns the full Assessment as structured content: id, score 0-100, marks (bar, clear, order, calm, craft), tally of rules (broken, partly, kept, not_visible), every frame found with a number, name and box, the screen/frame/arrangement it was classified as, an exhaustive improvements list (rank, level first|then|detail, what is seen, the one change, the gain, the rule ids, the places as 0-1 boxes, the frame numbers) and a verdict per rule. Every broken or partly kept rule has an improvement.
        With with_picture true you also get the screenshot with each frame boxed and numbered like the frame ids in the result, so you can say which part an improvement is about.
        What to do next: apply the improvements in order (first, then, detail), render the screen again, call assess_screen again and compare the score. system names an atomic system from list_types; leave it empty for the default. after is the id of your previous assessment of this screen: the result then carries after.score so you see the move (do this on every re-check). page_width is the width of the page in CSS pixels when the screenshot was taken (for example 1440); give it when you know it; the result then records it as page_width."""
        var = ctx.person_key_var()
        own = _key_of(ctx_)
        tok = var.set(own)  # the header of this MCP call, else the key this person saved
        act = _acting(ctx_, own)
        try:
            with act:
                try:
                    act.admit()
                except public.Refused as r:
                    return _err(r.message)
                try:
                    im = service.picture_from(image_base64=image_base64, path=path, assessment_id=assessment_id)
                    with accountrules.limits_context(await accountrules.reading_limits(act.req) if act.req is not None else {}):
                        a = await service.assess(im, system=system, after=after, page_width=service.check_page_width(page_width))
                except BaseException:
                    act.failed()
                    raise
                return await _result(a, with_picture)
        except StudioError as e:
            if e.need == "key":
                return _err("No Gemini key. Add the header X-Gemini-Key to this MCP connection (for example claude mcp add --transport http lean-design URL --header \"X-Gemini-Key: YOUR_KEY\"), or ask the person to save a key in the studio.")
            return _err(e.message)
        finally:
            var.reset(tok)

    @m.tool()
    @calllog.timed_mcp('get_assessment')
    async def get_assessment(assessment_id: str, with_picture: bool = False, ctx_: Context = None) -> CallToolResult:
        """Read a past assessment again, without a new reading (instant, free). Use it to compare an earlier result with the latest one, or to read the improvements again. Take the id from assess_screen or list_assessments. Returns the same full Assessment as assess_screen. To read the same picture again with the current rules and models, call assess_screen with assessment_id instead."""
        try:
            with _acting(ctx_, None):
                return await _result(service.get_assessment(assessment_id), with_picture)
        except StudioError as e:
            return _err(e.message)

    @m.tool()
    @calllog.timed_mcp('list_assessments')
    async def list_assessments(limit: int = 20, ctx_: Context = None) -> dict[str, Any]:
        """List the studio's past assessments, newest first, each with its id, time, score, screen name, tally and number of improvements. Use it to find the id of an earlier reading before get_assessment, or to see how the score moved over your fixes. It costs nothing."""
        with _acting(ctx_, None):
            return {"assessments": store.list_all(max(1, min(int(limit), 200)))}

    @m.tool()
    @calllog.timed_mcp('list_rules')
    async def list_rules(subject: str | None = None, query: str | None = None, ctx_: Context = None) -> dict[str, Any]:
        """List the Lean design rules as short cards (id, title, subject, weight). Optional subject keeps one subject, for example 'spacing-systems'; optional query keeps the cards that contain that text. Use it to find a rule, then get_rule for its full text, its test and its wrong and right examples. The rules come from the Lean source."""
        req = _account_request(ctx_)
        cards = (await asyncio.to_thread(accountrules.list_body, req))["rules"] if req is not None else service.rules_list()  # a person sees their own copies on the studio's list
        if subject:
            cards = [c for c in cards if str(c.get("subject", "")).lower() == subject.lower()]
        if query:
            q = query.lower()
            cards = [c for c in cards if q in str(c).lower()]
        return {"rules": cards}

    @m.tool()
    @calllog.timed_mcp('get_rule')
    async def get_rule(rule_id: str, ctx_: Context = None) -> dict[str, Any]:
        """Read one rule in full by id (for example 'COPY-4'): the rule, its objective test, a wrong and a right example, its weight and the numbers it uses. Use it when an improvement names a rule and you need the exact test before you change the screen."""
        try:
            req = _account_request(ctx_)
            return await asyncio.to_thread(accountrules.get_rule, req, rule_id) if req is not None else service.rule_get(rule_id)
        except StudioError as e:
            return {"error": e.message}

    async def _rules(fn: str, draft: dict, ctx_=None) -> CallToolResult:
        events: list[dict] = []
        req = _account_request(ctx_)
        if public.enabled() and req is None:
            return _err(NOT_OPEN)  # online, no tool writes the studio's own rules
        try:
            if req is not None:  # the person's COPY of a rule (or a rule of their own), kept in their account; the studio's source is not written
                d = accountrules._first(draft)
                rid = d.get("id")
                if rid:
                    copy = await asyncio.to_thread(accountrules.prepare, req, rid, draft)
                    res = await (accountrules.save_job if fn == "save" else accountrules.check_job)(req, rid, copy, events.append)
                elif fn == "save":
                    rid, mine = await asyncio.to_thread(accountrules.prepare_new, req, draft)
                    res = await accountrules.add_job(req, rid, mine, events.append)
                else:
                    res = await accountrules.check_job(req, None, None, events.append)
            else:
                res = await service.rules_job(fn, draft, events.append)
        except StudioError as e:
            return _err(e.message)
        out = {"result": res, "steps": events}
        return CallToolResult(content=[TextContent(type="text", text=_proof_text(res))], structuredContent=out)

    @m.tool()
    @calllog.timed_mcp('rule_examples')
    async def rule_examples(id: str, v: str | None = None, limit: int = 12) -> dict[str, Any]:
        """Show real screens that keep a rule or break it. Use it when you do not understand what a rule asks, or to check that a change of yours is the kind the rule wants. id is a rule id such as 'COPY-4'; v is 'kept' or 'broken' (leave it out for both); limit is how many (1 to 100, default 12). Returns {"kept": n, "broken": n, "items": [...]}: how many examples exist, and the surest first. Each item has the picture (pic, a path of this studio), the product and maker, the source page, the places on the picture (where), the names of the parts, and seen, the measured fact. An empty list means no examples have been collected for that rule."""
        try:
            return service.rule_examples(id, v, limit, 0)
        except StudioError as e:
            return {"error": e.message}

    @m.tool()
    @calllog.timed_mcp('check_rule')
    async def check_rule(draft: dict[str, Any], ctx_: Context = None) -> CallToolResult:
        """Run a draft rule through the Lean proof WITHOUT saving it. Use it before save_rule, or to see if a new rule contradicts an existing one. draft = {"id": "SPACE-3" or null (null adds a rule), "subject", "title", "rule", "test", "wrong", "right", "weight": 1|2|3, "values": [{"id","op","n":[..],"unit"}], "refs": ["COLOR-3"]}. Returns the proof: ok true or false, the steps, and the conflicts with other rules. It can take a minute. If ok is false, change the draft as the conflicts say and check again."""
        return await _rules("check", draft, ctx_)

    @m.tool()
    @calllog.timed_mcp('save_rule')
    async def save_rule(draft: dict[str, Any], ctx_: Context = None) -> CallToolResult:
        """Save a rule (new when draft.id is null, else a change to that rule). It runs the same proof as check_rule and writes the real Lean source ONLY when the proof passes; otherwise nothing changes. This edits the rule base that every later assessment uses, so call check_rule first and only save a rule you mean to keep. Returns {saved, proof, rule}."""
        return await _rules("save", draft, ctx_)

    @m.tool()
    @calllog.timed_mcp('list_types')
    async def list_types(system: str = "lean", level: str | None = None, q: str | None = None, limit: int = 40, offset: int = 0, ctx_: Context = None) -> dict[str, Any]:
        """List the screen-part types of an atomic system, 40 at a time. 'lean' is the built-in system (about 1,800 types); others are the person's own. level optional: atom, molecule, organism, template or page; q optional: text to look for in the name or kind. Each type has an id, a name, a kind, an arrangement line like r(icon, c(title!, body), button) and the count of real screens that hold it. Returns {"total", "types"}; page with offset. Use it to see which names an assessment can give to parts, and before add_type to avoid a duplicate."""
        try:
            req = _account_request(ctx_)
            if req is not None:  # lean and the person's own systems
                r = await asyncio.to_thread(accountlayouts.list_types, req, system, level, q, max(0, offset), max(1, min(int(limit), 200)))
                r["types"] = [{k: v for k, v in t.items() if k not in ("svg", "svgs")} for t in r["types"]]
                return r
            if not systems.exists(system):
                names = ", ".join(s["slug"] for s in systems.list_systems())
                return {"error": f"There is no system '{system}'. Systems: {names}."}
            r = systems.list_types(system, level, q, max(0, offset), max(1, min(int(limit), 200)))
            r["types"] = [{k: v for k, v in t.items() if k not in ("svg", "svgs")} for t in r["types"]]
            return r
        except StudioError as e:
            return {"error": e.message}

    @m.tool()
    @calllog.timed_mcp('draw_layout')
    async def draw_layout(line: str, width: int = 320) -> dict[str, Any]:
        """Draw an arrangement line as an SVG, to check that you wrote it right before add_type. A line looks like r(icon, c(title!, body), spacer, button): r is a row, c a column, names are parts, ! marks the main one. Returns {"svg": "..."} or {"error": "<what is wrong with the line>"}; if there is an error, fix the line and call again."""
        r = systems.draw_line(line, width)
        return r if isinstance(r, dict) else {"svg": r}

    @m.tool()
    @calllog.timed_mcp('add_type')
    async def add_type(system: str, name: str, level: str, line: str, kind: str | None = None, note: str | None = None, extends: str | None = None, ctx_: Context = None) -> dict[str, Any]:
        """Add a screen-part type to YOUR atomic system (not 'lean': it is read-only; create a system first in the studio or with POST /api/systems). The line is checked by drawing it, so run draw_layout first. level is atom, molecule, organism, template or page; extends names a parent type. The next assessment on that system can use the new type when it names parts. Returns the stored type, or {"error": ...} saying what to change."""
        try:
            body = {"name": name, "level": level, "line": line, "kind": kind, "note": note, "extends": extends}
            req = _account_request(ctx_)
            if req is not None:  # the person's own system, kept in their account; 'lean' answers that it is read-only
                t = await asyncio.to_thread(accountlayouts.add_type, req, system, body)
                return {k: v for k, v in t.items() if k != "svg"}
            if public.enabled():
                return {"error": NOT_OPEN}
            t = systems.add_type(system, body)
            return {k: v for k, v in t.items() if k != "svg"}
        except StudioError as e:
            return {"error": e.message}

    return m


def _proof_text(res) -> str:
    p = res.get("proof", res) if isinstance(res, dict) else {}
    if not isinstance(p, dict):
        return "Done."
    head = ("Saved. " if res.get("saved") else "Not saved. ") if "saved" in res else ""
    ok = p.get("ok")
    s = head + ("The Lean proof passes." if ok else "The Lean proof fails.")
    for c in p.get("conflicts", []):
        s += f"\n- {c.get('rule')} conflicts with {c.get('with')}: {c.get('why')}"
    return s


def main() -> None:
    from .secrets import install_log_filter
    install_log_filter()
    build_server().run("stdio")


if __name__ == "__main__":
    main()
