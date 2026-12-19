"""Teams: a signed-in person makes a team, brings members in by a link, and the team shares one copy of its rules and layouts.

Routes (all need a signed-in person; a visitor gets 401 "Sign in to do this."):
  GET    /api/teams                          the person's teams (role, members) and which one is active
  POST   /api/teams                          {name} a new team; the person is its owner and a member
  GET    /api/teams/{id}                     name, members; for the owner also the open invites
  POST   /api/teams/{id}/invites             (owner) {"link", "ends"}: a link <origin>/#/join/<token>, 14 days
  DELETE /api/teams/{id}/invites/{token}     (owner) the link stops working
  POST   /api/teams/join                     {token} the person joins; answers the team
  DELETE /api/teams/{id}/members/{user_id}   the owner removes a member; a member leaves with their own id
  DELETE /api/teams/{id}                     (owner) the team and its shared lines are gone
  PUT    /api/teams/active                   {id or null} the space the person works in (the cookie studio_team)

Where it lives: the tables team, team_member, team_invite, team_state and the function join_team of the account database, reached
through the Data API with the person's own token, exactly as accountdb.py does. Row level security there is the rule: this file
checks the same things first only to give a plain sentence. No email is sent: an invite is a link the owner gives to the member.
The shared kinds ("rule", "system", "layout") go to team_state when a team is active: see accountdb.py.
"""
import asyncio
import json
import logging
import re
import secrets
from urllib.parse import quote

from . import accountdb, accounts

log = logging.getLogger("studio.teams")

NOT_SET_UP = "Teams are not set up on this studio."
NO_TEAM = "There is no such team."
OWNER_ONLY = "Only the owner of the team can do this."
BAD_NAME = "Give the team a name of 1 to 80 characters."
BAD_LINK = "This invite link is not valid or has ended."
OWNER_STAYS = "The owner cannot leave the team. Delete the team instead."
NO_MEMBER = "That person is not in this team."
NO_INVITE = "There is no such invite."
LOST = "You are no longer in that team. You are back in Personal."
FAILED = "That did not work. Try again."
ID_RX = re.compile(r"[A-Za-z0-9_-]{1,64}")
TOKEN_RX = re.compile(r"[A-Za-z0-9_-]{24,128}")


class TeamError(Exception):
    def __init__(self, sentence: str, status: int):
        super().__init__(sentence)
        self.sentence, self.status = sentence, status


def _q(v: str) -> str:
    return quote(v, safe="")


def _call(request, method: str, path: str, body=None, prefer: str = ""):
    """One Data API call with the person's token: (status, parsed json or None). Never raises on a database refusal."""
    accounts.need(request)
    token = accounts.token_of(request)
    base = accountdb._api()
    if not base:
        raise TeamError(NOT_SET_UP, 503)
    if not token:
        raise accounts.SignInNeeded()
    headers = {"Authorization": f"Bearer {token}"}
    if prefer:
        headers["Prefer"] = prefer
    status, _, text = accounts.http(method, f"{base}{path}", body, headers)
    try:
        data = json.loads(text) if text.strip() else None
    except ValueError:
        data = None
    if not 200 <= status < 300:
        log.warning("teams: %s %s answered %s: %s", method, path.split("?")[0], status, text[:300])
    return status, data


def _ok(status: int, what: str = "") -> None:
    if not 200 <= status < 300:
        raise TeamError(FAILED, 502)


def _team_row(request, tid: str):
    """The team row when the person reads it (owner or member), else None."""
    if not ID_RX.fullmatch(tid or ""):
        return None
    status, rows = _call(request, "GET", f"/team?id=eq.{_q(tid)}&select=id,name,owner_id&limit=1")
    _ok(status)
    return rows[0] if rows else None


def _members(request, tid: str) -> list:
    status, rows = _call(request, "GET", f"/team_member?team_id=eq.{_q(tid)}&select=user_id,name,role,joined_at&order=joined_at.asc")
    _ok(status)
    return rows or []


def _view(request, row: dict, me: str, n: int) -> dict:
    return {"id": row["id"], "name": row["name"], "role": "owner" if row.get("owner_id") == me else "member", "members": n}


def _day(stamp) -> str:
    return str(stamp or "")[:10]


def _need_owner(request, tid: str) -> dict:
    me = accounts.need(request)["id"]
    row = _team_row(request, tid)
    if not row:
        raise TeamError(NO_TEAM, 404)
    if row.get("owner_id") != me:
        raise TeamError(OWNER_ONLY, 403)
    return row


def _cookie(response, request, value) -> None:
    if value:
        response.set_cookie(accounts.TEAM_COOKIE, value, httponly=True, samesite="lax", secure=accounts._secure(request), path="/", max_age=accounts.MAX_AGE)
    else:
        response.delete_cookie(accounts.TEAM_COOKIE, path="/", httponly=True, samesite="lax", secure=accounts._secure(request))


def mount(app) -> None:
    from fastapi import Request
    from fastapi.responses import JSONResponse

    @app.exception_handler(TeamError)
    async def _err(request, exc):
        return JSONResponse({"error": exc.sentence}, status_code=exc.status)

    @app.exception_handler(accountdb.TeamLeft)
    async def _left(request, exc):
        return JSONResponse({"error": exc.sentence}, status_code=exc.status)

    async def body_of(request: Request) -> dict:
        try:
            b = await request.json()
        except Exception:
            b = {}
        return b if isinstance(b, dict) else {}

    def run(fn, *a):
        return asyncio.to_thread(fn, *a)

    def mine(request):
        accounts.need(request)
        if not accountdb._api():
            raise TeamError(NOT_SET_UP, 503)

    def list_teams(request):
        me = accounts.need(request)["id"]
        status, teams = _call(request, "GET", "/team?select=id,name,owner_id,created_at&order=created_at.asc")
        _ok(status)
        status, members = _call(request, "GET", "/team_member?select=team_id,user_id")
        _ok(status)
        count: dict = {}
        for m in members or []:
            count[m["team_id"]] = count.get(m["team_id"], 0) + 1
        out = [_view(request, t, me, count.get(t["id"], 1)) for t in teams or []]
        active = getattr(request.state, "team_id", None)
        lost = bool(active) and active not in {t["id"] for t in out}
        return {"teams": out, "active": None if lost else active, "lost": LOST if lost else None}, lost

    @app.get("/api/teams")
    async def teams_list(request: Request):
        mine(request)
        body, lost = await run(list_teams, request)
        r = JSONResponse(body)
        if lost:
            _cookie(r, request, None)
        return r

    @app.post("/api/teams", status_code=201)
    async def teams_make(request: Request):
        mine(request)
        name = (await body_of(request)).get("name")
        name = name.strip() if isinstance(name, str) else ""
        if not 1 <= len(name) <= 80:
            raise TeamError(BAD_NAME, 400)

        def go():
            status, rows = _call(request, "POST", "/team", {"name": name}, "return=representation")
            _ok(status)
            row = rows[0]
            return {"team": _view(request, row, accounts.need(request)["id"], 1)}
        return await run(go)

    @app.put("/api/teams/active")
    async def teams_active(request: Request):
        mine(request)
        want = (await body_of(request)).get("id")
        if want is not None and not isinstance(want, str):
            raise TeamError(NO_TEAM, 404)
        if want:
            if not await run(_team_row, request, want):
                raise TeamError(NO_TEAM, 404)
        r = JSONResponse({"active": want or None})
        _cookie(r, request, want or None)
        return r

    @app.post("/api/teams/join")
    async def teams_join(request: Request):
        mine(request)
        tok = (await body_of(request)).get("token")
        tok = tok.strip() if isinstance(tok, str) else ""
        if not TOKEN_RX.fullmatch(tok):
            raise TeamError(BAD_LINK, 404)

        def go():
            me = accounts.need(request)
            status, got = _call(request, "POST", "/rpc/join_team", {"tok": tok, "member_name": me.get("name") or me.get("email") or "Member"})
            if not 200 <= status < 300 or not got:
                if status in (400, 401, 403, 404, 409, 422) or status >= 500:
                    raise TeamError(BAD_LINK, 404)
                raise TeamError(FAILED, 502)
            tid = got if isinstance(got, str) else (got[0] if isinstance(got, list) and got else (got.get("join_team") if isinstance(got, dict) else None))
            if isinstance(tid, dict):
                tid = next(iter(tid.values()), None)
            row = _team_row(request, str(tid or ""))
            if not row:
                raise TeamError(BAD_LINK, 404)
            return {"team": _view(request, row, me["id"], len(_members(request, row["id"])))}
        return await run(go)

    @app.get("/api/teams/{tid}")
    async def teams_one(tid: str, request: Request):
        mine(request)

        def go():
            me = accounts.need(request)["id"]
            row = _team_row(request, tid)
            if not row:
                raise TeamError(NO_TEAM, 404)
            members = _members(request, tid)
            out = {"id": row["id"], "name": row["name"], "role": "owner" if row["owner_id"] == me else "member", "you": me,
                   "members": [{"user_id": m["user_id"], "name": m.get("name") or (accounts.need(request).get("name") if m["user_id"] == me else "") or "", "role": m.get("role") or "member"} for m in members]}
            if row["owner_id"] == me:
                status, inv = _call(request, "GET", f"/team_invite?team_id=eq.{_q(tid)}&select=token,expires_at&order=created_at.asc")
                _ok(status)
                from datetime import datetime, timezone
                now = datetime.now(timezone.utc).isoformat()
                origin = accounts._origin(request)
                out["invites"] = [{"token": i["token"], "link": f"{origin}/#/join/{i['token']}", "ends": _day(i.get("expires_at"))}
                                  for i in inv or [] if not i.get("expires_at") or str(i["expires_at"])[:19] > now[:19]]
            return out
        return await run(go)

    @app.post("/api/teams/{tid}/invites", status_code=201)
    async def teams_invite(tid: str, request: Request):
        mine(request)

        def go():
            _need_owner(request, tid)
            token = secrets.token_urlsafe(24)
            status, rows = _call(request, "POST", "/team_invite", {"team_id": tid, "token": token}, "return=representation")
            _ok(status)
            return {"link": f"{accounts._origin(request)}/#/join/{token}", "ends": _day((rows or [{}])[0].get("expires_at"))}
        return await run(go)

    @app.delete("/api/teams/{tid}/invites/{token}")
    async def teams_invite_end(tid: str, token: str, request: Request):
        mine(request)

        def go():
            _need_owner(request, tid)
            status, rows = _call(request, "DELETE", f"/team_invite?team_id=eq.{_q(tid)}&token=eq.{_q(token)}", None, "return=representation")
            _ok(status)
            if not rows:
                raise TeamError(NO_INVITE, 404)
            return {"deleted": True}
        return await run(go)

    @app.delete("/api/teams/{tid}/members/{user_id}")
    async def teams_member_remove(tid: str, user_id: str, request: Request):
        mine(request)

        def go():
            me = accounts.need(request)["id"]
            row = _team_row(request, tid)
            if not row:
                raise TeamError(NO_TEAM, 404)
            if user_id == row["owner_id"]:
                raise TeamError(OWNER_STAYS, 400)
            if user_id != me and row["owner_id"] != me:
                raise TeamError(OWNER_ONLY, 403)
            status, rows = _call(request, "DELETE", f"/team_member?team_id=eq.{_q(tid)}&user_id=eq.{_q(user_id)}", None, "return=representation")
            _ok(status)
            if not rows:
                raise TeamError(NO_MEMBER, 404)
            return {"deleted": user_id}
        r = JSONResponse(await run(go))
        if user_id == accounts.need(request)["id"] and getattr(request.state, "team_id", None) == tid:
            _cookie(r, request, None)
        return r

    @app.delete("/api/teams/{tid}")
    async def teams_delete(tid: str, request: Request):
        mine(request)

        def go():
            _need_owner(request, tid)
            status, rows = _call(request, "DELETE", f"/team?id=eq.{_q(tid)}", None, "return=representation")
            _ok(status)
            if not rows:
                raise TeamError(FAILED, 502)
            return {"deleted": tid}
        r = JSONResponse(await run(go))
        if getattr(request.state, "team_id", None) == tid:
            _cookie(r, request, None)
        return r
