"""Teams: T1 to T9, against the fake sign-in service of test_accounts.py extended by a stand-in Data API of the four team tables and
the function join_team, which enforce the same rules as the database (owner, member, invite, state)."""
import datetime
import json
import secrets
import urllib.parse

import pytest

from test_accounts import Fake, sign_up

RID = "TYPE-5"
FLOOR = {"id": "typoTextFloor", "op": "≥", "n": [14], "unit": "px"}
LINE = "r(icon, c(title!, body), button)"
SIGN_IN = "Sign in to do this."
BAD_LINK = "This invite link is not valid or has ended."


class TeamFake(Fake):
    """The sign-in service, studio_state, and the tables team, team_member, team_invite, team_state with the rules of their policies."""

    def __init__(self):
        self.teams, self.members, self.invites, self.tstate = {}, {}, {}, {}
        super().__init__()

    def _handler(self):
        base, fake = super()._handler(), self

        class H(base):
            def do_GET(self):
                u = urllib.parse.urlsplit(self.path)
                return fake.api(self, "GET", u) if u.path.startswith("/rest/v1/team") else super().do_GET()

            def do_POST(self):
                u = urllib.parse.urlsplit(self.path)
                return fake.api(self, "POST", u) if u.path.startswith(("/rest/v1/team", "/rest/v1/rpc/join_team")) else super().do_POST()

            def do_DELETE(self):
                u = urllib.parse.urlsplit(self.path)
                return fake.api(self, "DELETE", u) if u.path.startswith("/rest/v1/team") else super().do_DELETE()
        return H

    def member(self, tid, uid):
        return (tid, uid) in self.members

    def owner(self, tid, uid):
        return tid in self.teams and self.teams[tid]["owner_id"] == uid

    @staticmethod
    def pick(rows, q):
        for col, vals in q.items():
            if col not in ("select", "order", "limit", "on_conflict") and vals[0].startswith("eq."):
                rows = [r for r in rows if str(r.get(col)) == vals[0][3:]]
        return rows

    def api(self, h, method, u):
        uid = self.user_of_bearer(h)
        if not uid:
            return h.send(401, {"code": "PGRST302", "message": "missing authentication credentials"})
        q = urllib.parse.parse_qs(u.query)
        table = u.path.rsplit("/", 1)[-1]
        body = h.body() if method == "POST" else None
        refuse = lambda: h.send(403, {"code": "42501", "message": "new row violates row-level security policy"})  # noqa: E731
        if table == "join_team":
            inv = self.invites.get(body.get("tok"))
            if not inv or inv["expires_at"] < datetime.datetime.now(datetime.timezone.utc).isoformat():
                return h.send(400, {"code": "P0001", "message": "invite not valid"})
            self.members.setdefault((inv["team_id"], uid), {"team_id": inv["team_id"], "user_id": uid, "name": body["member_name"], "role": "member", "joined_at": self.now()})
            return h.send(200, inv["team_id"])
        if table == "team":
            if method == "POST":
                name = body.get("name", "")
                if not 1 <= len(name) <= 80:
                    return h.send(400, {"code": "23514", "message": "check constraint"})
                tid = secrets.token_hex(6)
                row = {"id": tid, "name": name, "owner_id": uid, "created_at": self.now()}
                self.teams[tid] = row
                self.members[(tid, uid)] = {"team_id": tid, "user_id": uid, "name": "", "role": "owner", "joined_at": self.now()}
                return h.send(201, [row])
            rows = self.pick([t for t in self.teams.values() if self.member(t["id"], uid)], q)
            if method == "DELETE":
                rows = [t for t in rows if t["owner_id"] == uid]
                for t in rows:
                    self.teams.pop(t["id"])
                    self.members = {k: v for k, v in self.members.items() if k[0] != t["id"]}
                    self.invites = {k: v for k, v in self.invites.items() if v["team_id"] != t["id"]}
                    self.tstate = {k: v for k, v in self.tstate.items() if k[0] != t["id"]}
            return h.send(200, rows)
        if table == "team_member":
            if method == "POST":
                return refuse()
            rows = self.pick([m for m in self.members.values() if self.member(m["team_id"], uid)], q)
            if method == "DELETE":
                rows = [m for m in rows if m["role"] != "owner" and (m["user_id"] == uid or self.owner(m["team_id"], uid))]
                for m in rows:
                    self.members.pop((m["team_id"], m["user_id"]))
            return h.send(200, rows)
        if table == "team_invite":
            if method == "POST":
                if not self.owner(body.get("team_id"), uid):
                    return refuse()
                if len(body.get("token", "")) < 24:
                    return h.send(400, {"code": "23514", "message": "check constraint"})
                row = {"token": body["token"], "team_id": body["team_id"], "created_by": uid, "created_at": self.now(),
                       "expires_at": (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=14)).isoformat()}
                self.invites[row["token"]] = row
                return h.send(201, [row])
            rows = self.pick([i for i in self.invites.values() if self.owner(i["team_id"], uid)], q)
            if method == "DELETE":
                for i in rows:
                    self.invites.pop(i["token"])
            return h.send(200, rows)
        if table == "team_state":
            if method == "POST":
                if not self.member(body.get("team_id"), uid):
                    return refuse()
                k = (body["team_id"], body["kind"], body["key"])
                if k in self.tstate and "ignore-duplicates" in h.headers.get("Prefer", ""):
                    return h.send(201, [])
                self.tstate[k] = {**body, "updated_by": uid}
                return h.send(201, [self.tstate[k]])
            rows = self.pick([r for r in self.tstate.values() if self.member(r["team_id"], uid)], q)
            if method == "DELETE":
                for r in rows:
                    self.tstate.pop((r["team_id"], r["kind"], r["key"]))
                return h.send(200, rows)
            return h.send(200, sorted(rows, key=lambda r: r.get("updated_at", ""), reverse=True))
        return h.send(404, {"code": "PGRST205", "message": "no such table"})

    @staticmethod
    def now():
        return datetime.datetime.now(datetime.timezone.utc).isoformat()


@pytest.fixture
def tf(monkeypatch):
    from server import accountdb, accounts, service
    monkeypatch.setattr(service, "lean_available", lambda: False)      # these tests are about sharing; the Lean check has its own file (test_account_proof.py)
    f = TeamFake()
    monkeypatch.setenv("NEON_AUTH_BASE_URL", f.base)
    monkeypatch.setenv("NEON_DATA_API_URL", f.data)
    accounts.reset()
    accountdb._memory.clear()
    yield f
    f.close()
    accounts.reset()


def person(make_client, name):
    c = make_client()
    r = sign_up(c, email=f"{name}@example.com", name=name.title())
    assert r.status_code == 200, r.text
    return c, r.json()["account"]["id"]


def make_team(c, name="Studio team"):
    r = c.post("/api/teams", json={"name": name})
    assert r.status_code == 201, r.text
    return r.json()["team"]["id"]


def invite_token(c, tid):
    r = c.post(f"/api/teams/{tid}/invites")
    assert r.status_code == 201, r.text
    return r.json()["link"].rsplit("/", 1)[-1]


def work_in(c, tid):
    r = c.put("/api/teams/active", json={"id": tid})
    assert r.status_code == 200 and r.json() == {"active": tid}, r.text


def together(make_client):
    """A owns a team, B joined it; both work in it."""
    a, aid = person(make_client, "ann")
    b, bid = person(make_client, "bob")
    tid = make_team(a)
    r = b.post("/api/teams/join", json={"token": invite_token(a, tid)})
    assert r.status_code == 200, r.text
    work_in(a, tid)
    work_in(b, tid)
    return a, aid, b, bid, tid


def last(resp) -> dict:
    return json.loads([ln for ln in resp.text.splitlines() if ln.strip()][-1])


# ---- T1
def test_t1_a_person_makes_a_team_and_is_its_owner_and_a_member(tf, make_client):
    a, aid = person(make_client, "ann")
    r = a.post("/api/teams", json={"name": "  Studio team "})
    assert r.status_code == 201 and r.json()["team"]["name"] == "Studio team"
    assert r.json()["team"]["role"] == "owner" and r.json()["team"]["members"] == 1
    tid = r.json()["team"]["id"]
    one = a.get(f"/api/teams/{tid}").json()
    assert one["role"] == "owner" and [m["user_id"] for m in one["members"]] == [aid] and one["members"][0]["role"] == "owner"
    assert one["invites"] == []
    lst = a.get("/api/teams").json()
    assert lst["teams"] == [{"id": tid, "name": "Studio team", "role": "owner", "members": 1}] and lst["active"] is None
    for bad in ("", "   ", "x" * 81, None):
        r = a.post("/api/teams", json={"name": bad})
        assert r.status_code == 400 and r.json() == {"error": "Give the team a name of 1 to 80 characters."}
    assert owner_row(tf, tid) == aid


def owner_row(tf, tid):
    return tf.teams[tid]["owner_id"]


# ---- T2
def test_t2_the_owner_makes_an_invite_link_and_a_second_account_joins_with_it(tf, make_client):
    a, aid = person(make_client, "ann")
    b, bid = person(make_client, "bob")
    tid = make_team(a)
    r = a.post(f"/api/teams/{tid}/invites")
    assert r.status_code == 201 and set(r.json()) == {"link", "ends"}
    link = r.json()["link"]
    assert link.startswith("http://127.0.0.1:8620/#/join/")
    tok = link.rsplit("/", 1)[-1]
    assert len(tok) == 32 and tok.replace("-", "").replace("_", "").isalnum()
    # the server keeps the end in UTC and gives its UTC day: the local day differs from it for some hours of each day
    assert r.json()["ends"] == (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=14)).date().isoformat()
    inv = a.get(f"/api/teams/{tid}").json()["invites"]
    assert [i["link"] for i in inv] == [link] and inv[0]["ends"] == r.json()["ends"]
    j = b.post("/api/teams/join", json={"token": tok})
    assert j.status_code == 200 and j.json()["team"] == {"id": tid, "name": "Studio team", "role": "member", "members": 2}
    for c in (a, b):
        got = c.get(f"/api/teams/{tid}").json()
        assert sorted(m["user_id"] for m in got["members"]) == sorted([aid, bid]) and len(got["members"]) == 2
    assert next(m for m in a.get(f"/api/teams/{tid}").json()["members"] if m["user_id"] == bid)["name"] == "Bob"
    assert "invites" not in b.get(f"/api/teams/{tid}").json()
    assert [t["role"] for t in b.get("/api/teams").json()["teams"]] == ["member"]
    r = a.delete(f"/api/teams/{tid}/invites/{tok}")
    assert r.status_code == 200 and a.get(f"/api/teams/{tid}").json()["invites"] == []
    assert a.delete(f"/api/teams/{tid}/invites/{tok}").status_code == 404


# ---- T3
def test_t3_an_unknown_or_expired_token_answers_404_with_one_sentence(tf, make_client):
    a, _ = person(make_client, "ann")
    b, _ = person(make_client, "bob")
    tid = make_team(a)
    for tok in (secrets.token_urlsafe(24), "short", "x" * 300, ""):
        r = b.post("/api/teams/join", json={"token": tok})
        assert r.status_code == 404 and r.json() == {"error": BAD_LINK}
    tok = invite_token(a, tid)
    tf.invites[tok]["expires_at"] = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=1)).isoformat()
    r = b.post("/api/teams/join", json={"token": tok})
    assert r.status_code == 404 and r.json() == {"error": BAD_LINK}
    assert a.get(f"/api/teams/{tid}").json()["invites"] == []        # an invite past its end is not listed
    assert b.get("/api/teams").json()["teams"] == []


# ---- T4
def test_t4_a_layout_system_of_the_owner_is_listed_for_the_member_and_a_rule_copy_of_the_member_is_yours_for_the_owner(tf, make_client):
    a, aid, b, bid, tid = together(make_client)
    assert a.post("/api/systems", json={"name": "Shared", "slug": "shared"}).status_code == 201
    assert a.post("/api/systems/shared/types", json={"name": "Row", "level": "molecule", "line": LINE}).status_code == 201
    got = b.get("/api/systems").json()["systems"]
    assert "shared" in [s["slug"] for s in got] and next(s for s in got if s["slug"] == "shared")["types"] == 1
    assert [t["id"] for t in b.get("/api/systems/shared/types").json()["types"]] == ["row"]
    assert any(k[1:] == ("system", "shared") for k in tf.tstate)
    assert not any(k[1] == "system" for k in tf.rows)
    card = lambda c: next(r for r in c.get("/api/rules").json()["rules"] if r["id"] == RID)  # noqa: E731
    w = 1 if card(a)["weight"] != 1 else 2
    r = b.put(f"/api/rules/{RID}", json={"id": RID, "weight": w, "values": [FLOOR]})
    assert r.status_code == 200 and last(r)["done"]["saved"] is True
    mine = card(a)
    assert mine["yours"] is True and mine["weight"] == w
    assert any(k[1:] == ("rule", RID) for k in tf.tstate)


# ---- T5
def test_t5_a_person_outside_the_team_sees_none_of_it(tf, make_client):
    a, aid, b, bid, tid = together(make_client)
    a.post("/api/systems", json={"name": "Shared", "slug": "shared"})
    tok = invite_token(a, tid)
    c, cid = person(make_client, "cleo")
    assert c.get("/api/teams").json() == {"teams": [], "active": None, "lost": None}
    r = c.get(f"/api/teams/{tid}")
    assert r.status_code == 404 and r.json() == {"error": "There is no such team."}
    assert c.put("/api/teams/active", json={"id": tid}).status_code == 404
    assert "shared" not in [s["slug"] for s in c.get("/api/systems").json()["systems"]]
    c.cookies.set("studio_team", tid)        # a cookie names the team, the database still says no
    assert "shared" not in [s["slug"] for s in c.get("/api/systems").json()["systems"]]
    assert c.get("/api/teams").json()["lost"] == "You are no longer in that team. You are back in Personal."
    for call in (c.delete(f"/api/teams/{tid}"), c.post(f"/api/teams/{tid}/invites"), c.delete(f"/api/teams/{tid}/members/{bid}"), c.delete(f"/api/teams/{tid}/invites/{tok}")):
        assert call.status_code == 404, call.text
    assert tid in tf.teams


# ---- T6
def test_t6_personal_work_is_untouched(tf, make_client):
    a, aid = person(make_client, "ann")
    b, bid = person(make_client, "bob")
    tid = make_team(a)
    b.post("/api/teams/join", json={"token": invite_token(a, tid)})
    assert a.post("/api/systems", json={"name": "Mine", "slug": "mine"}).status_code == 201     # personal, no team active
    work_in(a, tid)
    work_in(b, tid)
    assert "mine" not in [s["slug"] for s in b.get("/api/systems").json()["systems"]]
    assert "mine" not in [s["slug"] for s in a.get("/api/systems").json()["systems"]]            # the team's space shows the team's systems only
    assert a.post("/api/systems", json={"name": "Ours", "slug": "ours"}).status_code == 201
    assert "ours" in [s["slug"] for s in b.get("/api/systems").json()["systems"]]
    r = a.put("/api/teams/active", json={"id": None})
    assert r.status_code == 200 and r.json() == {"active": None} and "studio_team" in r.headers["set-cookie"] and "Max-Age=0" in r.headers["set-cookie"]
    slugs = [s["slug"] for s in a.get("/api/systems").json()["systems"]]
    assert "mine" in slugs and "ours" not in slugs
    assert any(k[1:] == ("system", "mine") and k[0] == aid for k in tf.rows) and not any(k[1] == "system" and k[2] == "ours" for k in tf.rows)
    assert any(k[1:] == ("system", "ours") for k in tf.tstate) and not any(k[1:] == ("system", "mine") for k in tf.tstate)


# ---- T7
def test_t7_the_owner_removes_the_member_and_the_members_next_call_falls_back_to_personal(tf, make_client):
    a, aid, b, bid, tid = together(make_client)
    a.post("/api/systems", json={"name": "Ours", "slug": "ours"})
    assert "ours" in [s["slug"] for s in b.get("/api/systems").json()["systems"]]
    r = a.delete(f"/api/teams/{tid}/members/{bid}")
    assert r.status_code == 200 and r.json() == {"deleted": bid}
    r = b.get("/api/systems")
    assert r.status_code == 200 and "ours" not in [s["slug"] for s in r.json()["systems"]]
    assert "studio_team=;" in r.headers["set-cookie"] and "Max-Age=0" in r.headers["set-cookie"]
    assert b.cookies.get("studio_team") is None
    again = b.get("/api/teams").json()
    assert again["active"] is None and again["teams"] == []
    # a write by a person who is gone is refused with one sentence, never put in Personal
    b.cookies.set("studio_team", tid)
    r = b.post("/api/systems", json={"name": "Late", "slug": "late"})
    assert r.status_code == 409 and r.json() == {"error": "You are no longer in that team. You are back in Personal."}
    assert not any(k[1:] == ("system", "late") for k in tf.tstate)
    # leaving: a member goes with their own id, the cookie is cleared
    b2 = b.post("/api/teams/join", json={"token": invite_token(a, tid)})
    assert b2.status_code == 200
    work_in(b, tid)
    r = b.delete(f"/api/teams/{tid}/members/{bid}")
    assert r.status_code == 200 and "Max-Age=0" in r.headers["set-cookie"]
    assert len(a.get(f"/api/teams/{tid}").json()["members"]) == 1


# ---- T8
def test_t8_a_member_cannot_invite_remove_others_or_delete_the_team(tf, make_client):
    a, aid, b, bid, tid = together(make_client)
    owner_only = {"error": "Only the owner of the team can do this."}
    r = b.post(f"/api/teams/{tid}/invites")
    assert r.status_code == 403 and r.json() == owner_only
    tok = invite_token(a, tid)
    r = b.delete(f"/api/teams/{tid}/invites/{tok}")
    assert r.status_code == 403 and r.json() == owner_only
    r = b.delete(f"/api/teams/{tid}/members/{aid}")
    assert r.status_code == 400 and r.json() == {"error": "The owner cannot leave the team. Delete the team instead."}
    c, cid = person(make_client, "cleo")
    c.post("/api/teams/join", json={"token": tok})
    r = b.delete(f"/api/teams/{tid}/members/{cid}")
    assert r.status_code == 403 and r.json() == owner_only
    r = b.delete(f"/api/teams/{tid}")
    assert r.status_code == 403 and r.json() == owner_only
    assert tid in tf.teams and len([m for m in tf.members if m[0] == tid]) == 3 and tok in tf.invites
    r = a.delete(f"/api/teams/{tid}")                 # the owner can: the team and its shared lines go
    assert r.status_code == 200 and r.json() == {"deleted": tid} and tid not in tf.teams
    assert b.get(f"/api/teams/{tid}").status_code == 404


# ---- T9
ROUTES = [("GET", "/api/teams", None), ("POST", "/api/teams", {"name": "x"}), ("GET", "/api/teams/abc", None),
          ("POST", "/api/teams/abc/invites", None), ("DELETE", "/api/teams/abc/invites/tok", None), ("POST", "/api/teams/join", {"token": "x" * 32}),
          ("DELETE", "/api/teams/abc/members/u1", None), ("DELETE", "/api/teams/abc", None), ("PUT", "/api/teams/active", {"id": None})]


def hit(c, m, p, body):
    return c.request(m, p, json=body) if body is not None else c.request(m, p)


def test_t9_a_visitor_gets_401_on_every_route(tf, make_client):
    c = make_client()
    for m, p, body in ROUTES:
        r = hit(c, m, p, body)
        assert r.status_code == 401 and r.json() == {"error": SIGN_IN}, (m, p, r.status_code, r.text)


def test_t9_in_public_mode_a_visitor_gets_401_and_a_signed_in_person_reaches_the_routes(tf, make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    v = make_client()
    for m, p, body in ROUTES:
        r = hit(v, m, p, body)
        assert r.status_code == 401 and r.json() == {"error": SIGN_IN}, (m, p, r.status_code, r.text)
    a, aid = person(make_client, "ann")
    b, bid = person(make_client, "bob")
    tid = make_team(a)
    assert a.get("/api/teams").json()["teams"][0]["id"] == tid
    assert b.post("/api/teams/join", json={"token": invite_token(a, tid)}).status_code == 200
    work_in(b, tid)
    assert b.delete(f"/api/teams/{tid}/members/{bid}").status_code == 200
    assert a.delete(f"/api/teams/{tid}").status_code == 200


def test_the_teams_are_not_set_up_without_the_database(make_client, monkeypatch):
    monkeypatch.delenv("NEON_DATA_API_URL", raising=False)
    from server import accounts
    monkeypatch.setattr(accounts, "current", lambda request: {"id": "u", "email": "", "name": ""})
    r = make_client().get("/api/teams")
    assert r.status_code == 503 and r.json() == {"error": "Teams are not set up on this studio."}
