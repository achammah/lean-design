"""Rules per account: a signed-in person edits their own copy of a rule; the studio's rule source is never written.

A copy is one line of the person's account, kind "rule", key = the rule id (accountdb.put/get/list/delete):
  {"weight": 1|2|3, "off": true, "values": {value id: {"op", "n": [figures], "unit"}}, "words": {"title"|"rule"|"test"|"wrong"|"right": text}}
A rule of the person's own has an id "MY-<n>" and holds {"mine": true, "title", "rule", "test", "wrong", "right", "ask", "weight", "applies_to"}.

What it does, each part without Lean (the hosted copy has no proof tool):
  signed(request)                        -> True when somebody is signed in; nothing here is called for a visitor, so the old routes stay as they were
  prepare(request, rid, body)            -> the checked copy (raises StudioError 400/404 with one sentence); body is what the rules page sends
  save_job / check_job                   -> NDJSON jobs of PUT /api/rules/{rid} and POST /api/rules/check
  add_job                                -> POST /api/rules: a new own rule "MY-<n>"
  remove(request, rid)                   -> DELETE /api/rules/{rid}: "Use the studio's rule"
  list_body / get_rule                   -> the rules pages with the person's values and the mark "yours"
  decorate / decorate_list               -> a reading seen with the person's weights and rules switched off, through the Tune path (server/taste.py)
  limits_for(request)                    -> {rule: {value id: limit}} for engine/overrides.use(...) around the person's own reading
The limits of a copy reach only the rules that read their limits through `limit(...)` of engine/rules/typography.py; a new own rule is saved and
listed but the engine cannot take an extra question at run time, so it carries the mark NOT_READ."""
from __future__ import annotations

import asyncio
import json
import math
import os
import re
import signal
import subprocess
import sys
import threading

from . import accountdb, accounts, service, taste
from .errors import StudioError

PROOF_SENTENCE = "This check runs when the studio's proof tool is online."
TIMEOUT = 120            # seconds a check of Lean may take before it is stopped
MAX_CHECKS = 1           # checks of Lean at once on the whole server: the hosted copy has 2 GB and a whole proof or a long reading needs several GB beside it
WAITING = "Waiting for the proof tool"
REL_SIGN = {"atLeast": "≥", "atMost": "≤", "exactly": "=", "between": "range", "under": "<", "about": "≈", "oneOf": "oneOf", "never": "never"}
NOT_READ = "Not yet read by the tool"
MINE_ID = re.compile(r"^MY-(\d{1,6})$")
WORDS = ("title", "rule", "test", "wrong", "right")
MAX_TEXT = 2000


def signed(request) -> bool:
    return accounts.current(request) is not None


def _rows(request) -> dict:
    return {r["key"]: r["value"] for r in accountdb.list(request, "rule") if isinstance(r.get("value"), dict)}


# ---------------------------------------------------------------- checking what the page sends
def _figures(n, what):
    if not isinstance(n, list) or not n or len(n) > 8:
        raise StudioError(f"The number {what} needs its figures, for example [24].", 400)
    out = []
    for x in n:
        if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0:
            raise StudioError(f"The number {what} must be 0 or more.", 400)
        out.append(x)
    return out


def _check_values(rid: str, rule: dict, values) -> dict:
    from engine.limits import limit_info
    from engine.overrides import as_limit
    if not isinstance(values, list):
        raise StudioError("Send values as a list.", 400)
    known = {v.get("id") for v in (rule.get("values") or []) if isinstance(v, dict)} | set(limit_info(rid))
    out = {}
    for v in values:
        vid = v.get("id") if isinstance(v, dict) else None
        if not isinstance(vid, str) or vid not in known:
            raise StudioError(f"The rule {rid} has no number called {vid}.", 400)
        n = _figures(v.get("n"), vid)
        if vid in limit_info(rid) and as_limit(rid, vid, n) is None:
            raise StudioError(f"The number {vid} does not take {len(n)} figure{'s' if len(n) != 1 else ''} in this way. Keep to its own shape.", 400)
        op = v.get("op")
        if op not in REL_SIGN.values():       # a value sent with no sign keeps the sign of the studio's value
            op = REL_SIGN.get((limit_info(rid).get(vid) or {}).get("rel"), "≥")
        out[vid] = {"op": op, "n": n, "unit": (v.get("unit") or "").strip()}
    return out


def _weight(x) -> int:
    if isinstance(x, bool) or not isinstance(x, (int, float)) or int(x) != x or int(x) not in (1, 2, 3):
        raise StudioError("The weight is 1, 2 or 3.", 400)
    return int(x)


def _text(v, what: str) -> str:
    if not isinstance(v, str) or not v.strip() or len(v) > MAX_TEXT:
        raise StudioError(f"The {what} needs words, up to {MAX_TEXT} letters.", 400)
    return v.strip()


def _first(body) -> dict:
    if isinstance(body, dict) and isinstance(body.get("drafts"), list) and body["drafts"] and isinstance(body["drafts"][0], dict):
        return body["drafts"][0]
    if not isinstance(body, dict):
        raise StudioError("Send the rule draft as a JSON object.", 400)
    return body


def prepare(request, rid: str, body) -> dict:
    """The copy to keep for rule `rid` after this draft, merged into the person's earlier copy."""
    draft = _first(body)
    studio = service.rule_get(rid)                      # 404 for a rule that does not exist
    old = accountdb.get(request, "rule", rid) or {}
    new = {k: v for k, v in old.items() if k in ("weight", "off", "values", "words")}
    changed = False
    if "off" in draft:
        if not isinstance(draft["off"], bool):
            raise StudioError("off is true or false.", 400)
        if draft["off"] != bool(new.get("off")):      # the page sends the switch every time: only a move of it is a change
            changed = True
            if draft["off"]:
                new["off"] = True
            else:
                new.pop("off", None)                  # on again: the copy no longer says off
    if draft.get("values"):
        new["values"] = {**(new.get("values") or {}), **_check_values(rid, studio, draft["values"])}
        changed = True
    words = {}
    for k in WORDS:
        if isinstance(draft.get(k), str) and draft[k].strip() and draft[k].strip() != (studio.get(k) or "").strip():
            words[k] = _text(draft[k], k)
    if words:
        new["words"] = {**(new.get("words") or {}), **words}
        changed = True
    if draft.get("weight") is not None:
        w = _weight(draft["weight"])
        if w != new.get("weight", studio.get("weight")):      # a weight that differs from the person's current one (their copy's, else the studio's) is a change
            changed = True
            if w == studio.get("weight"):
                new.pop("weight", None)                       # back to the studio's own weight: the copy holds none
            else:
                new["weight"] = w
    if not changed:
        raise StudioError(f"The draft changes nothing in {rid}.", 400)
    return new


def _proof(steps_note=True) -> dict:
    steps = [{"step": "write", "state": "pass", "text": "Your copy is in order", "with": []},
             {"step": "numbers", "state": "pass", "text": "The figures are inside what the rule allows", "with": []},
             {"step": "references", "state": "pass", "text": "Nothing to link", "with": []},
             {"step": "contradictions", "state": "skip", "text": PROOF_SENTENCE, "with": []},
             {"step": "build", "state": "skip", "text": PROOF_SENTENCE, "with": []}]
    return {"ok": True, "seconds": 0, "steps": steps, "conflicts": [], "note": PROOF_SENTENCE, "copy": True}


async def _run(emit, proof):
    for s in proof["steps"]:
        emit(s)
        await asyncio.sleep(0)


# ---------------------------------------------------------------- the proof of a change, on a private copy of the Lean project
_person_locks: dict = {}
_guard = threading.Lock()
_slots = threading.BoundedSemaphore(MAX_CHECKS)


def lean_values(rid: str, copy: dict) -> list:
    """The values of a copy as the rules page sends them: what Lean checks. Nothing for a rule of the person's own or a copy with no figure."""
    if MINE_ID.match(rid):
        return []
    return [{"id": k, "op": v["op"], "n": v["n"], "unit": v.get("unit", "")} for k, v in (copy.get("values") or {}).items()]


def _child_cmd() -> list:
    return [sys.executable, "-m", "server.accountrules"]


def _start(spec):
    """spec = (command, environment, folder to run in). A new session, so that the whole group (lake, lean) can be stopped together."""
    cmd, env, cwd = spec
    return subprocess.Popen(cmd, cwd=cwd, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, start_new_session=True)


def _finished(proc):
    """Called once when a check has ended, however it ended."""


def _step(state: str, text: str) -> dict:
    return {"step": "contradictions", "state": state, "text": text, "with": []}


def _stop(proc):
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    proc.wait()


def _run_child(draft: dict, emit) -> dict:
    """The quick clash check of the studio (rulesvc/quick.py) in a child process that can be stopped: it runs `lake env lean` on the built library through the ONE warm
    copy that rulesvc keeps for the whole server (rulesvc-warm-*, made once, reused by every check). Nothing is built and no copy is made per check."""
    from . import config
    proc, got, lines = None, {}, []
    try:
        proc = _start((_child_cmd(), {**os.environ, "PYTHONPATH": str(config.STUDIO_DIR)}, str(config.STUDIO_DIR)))

        def read():
            for ln in proc.stdout:
                try:
                    m = json.loads(ln)
                except ValueError:
                    lines.append(ln)
                    continue
                if isinstance(m, dict) and "ev" in m:
                    emit(m["ev"])
                elif isinstance(m, dict) and "done" in m:
                    got["done"] = m["done"]
        t = threading.Thread(target=read, daemon=True)
        t.start()
        try:
            proc.stdin.write(json.dumps({"draft": draft}))
            proc.stdin.close()
        except (BrokenPipeError, OSError):
            pass
        try:
            proc.wait(timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            _stop(proc)
            t.join(5)
            text = f"The check took longer than {TIMEOUT} seconds and was stopped. Nothing was saved."
            emit(_step("fail", text))
            return {"ok": False, "seconds": TIMEOUT, "steps": [_step("fail", text)], "conflicts": [], "timeout": True}
        t.join(5)
        if "done" not in got:
            text = "The proof tool stopped before it answered. Nothing was saved."
            emit(_step("fail", text))
            return {"ok": False, "seconds": 0, "steps": [_step("fail", text)], "conflicts": [], "log": "".join(lines)[-600:]}
        return got["done"]
    finally:
        if proc is not None:
            if proc.poll() is None:
                _stop(proc)
            _finished(proc)


def _prove_sync(who: str, draft: dict, emit) -> dict:
    """One check at a time for a person and MAX_CHECKS on the server; a check that has to wait says so."""
    with _guard:
        mine = _person_locks.setdefault(who, threading.Lock())
    if not mine.acquire(blocking=False):
        emit(_step("run", WAITING))
        mine.acquire()
    try:
        if not _slots.acquire(blocking=False):
            emit(_step("run", WAITING))
            _slots.acquire()
        try:
            return _run_child(draft, emit)
        finally:
            _slots.release()
    finally:
        mine.release()


async def _checked(request, rid: str, copy: dict, emit) -> dict:
    """The proof of this change. Lean on the machine and a figure to prove: the real check. Otherwise the old steps and the old sentence."""
    values = lean_values(rid, copy)
    if not values or not service.lean_available():
        proof = _proof()
        await _run(emit, proof)
        return proof
    loop = asyncio.get_running_loop()

    def say(ev):
        loop.call_soon_threadsafe(emit, ev)
    proof = await asyncio.to_thread(_prove_sync, accounts.need(request)["id"], {"id": rid, "values": values}, say)
    steps = proof.get("steps") or []
    if not proof.get("ok") and steps and steps[-1].get("step") == "write" and str(steps[-1].get("text", "")).startswith("The draft changes nothing"):
        proof = {**proof, "ok": True, "steps": [s for s in steps if s.get("state") != "fail"], "conflicts": []}      # the figures are the studio's own: nothing to prove
    if proof.get("ok"):
        last = {"step": "build", "state": "skip", "text": "The whole proof runs when the studio saves a rule; a copy needs the check above.", "with": []}
        emit(last)
        proof = {**proof, "steps": [*proof.get("steps", []), last], "copy": True}
    return proof


async def save_job(request, rid: str, copy: dict, emit):
    proof = await _checked(request, rid, copy, emit)
    if not proof.get("ok"):                           # all or none: a check that failed saves nothing
        return {"saved": False, "mine": True, "proof": proof, "rule": None}
    if copy:
        await asyncio.to_thread(accountdb.put, request, "rule", rid, copy)
    else:                                              # every part is the studio's again: no copy is kept
        await asyncio.to_thread(accountdb.delete, request, "rule", rid)
    return {"saved": True, "mine": True, "proof": proof, "rule": await asyncio.to_thread(get_rule, request, rid)}


async def check_job(request, rid: str, copy: dict, emit):
    proof = await _checked(request, rid, copy, emit)
    return {"saved": False, "mine": True, "proof": proof, "rule": None}


async def remove(request, rid: str) -> dict:
    if not await asyncio.to_thread(accountdb.delete, request, "rule", rid):
        raise StudioError(f"You have no copy of {rid}.", 404)
    return {"deleted": rid}


# ---------------------------------------------------------------- a rule of the person's own
def _next_id(rows: dict) -> str:
    top = max([int(m.group(1)) for k in rows if (m := MINE_ID.match(k))] or [0])
    return f"MY-{top + 1}"


def prepare_new(request, body) -> tuple[str, dict]:
    draft = _first(body)
    rows = _rows(request)
    if len([k for k in rows if MINE_ID.match(k)]) >= 100:
        raise StudioError("You have 100 rules of your own. Remove one first.", 400)
    mine = {"mine": True, "title": _text(draft.get("title"), "title")[:120], "rule": _text(draft.get("rule"), "rule"),
            "weight": _weight(draft.get("weight", 2)), "applies_to": str(draft.get("applies_to") or draft.get("subject") or "")[:60]}
    for k in ("test", "wrong", "right", "ask"):
        if draft.get(k):
            mine[k] = _text(draft[k], k)
    return _next_id(rows), mine


async def add_job(request, rid: str, mine: dict, emit):
    proof = _proof()
    await _run(emit, proof)
    await asyncio.to_thread(accountdb.put, request, "rule", rid, mine)
    return {"saved": True, "mine": True, "proof": proof, "rule": _mine_card(rid, mine, full=True)}


def _mine_card(rid: str, c: dict, full=False) -> dict:
    out = {"id": rid, "title": c["title"], "subject": c.get("applies_to") or "mine", "subject_name": "Your rules", "weight": c.get("weight", 2), "sentence": c["rule"], "say": c["rule"],
           "yours": True, "mine": True, "not_read": NOT_READ, "examples": {"kept": 0, "broken": 0}}
    if full:
        out.update({"rule": c["rule"], "test": c.get("test", ""), "wrong": c.get("wrong", ""), "right": c.get("right", ""), "ask": c.get("ask", ""),
                    "values": [], "refs": []})
    return out


# ---------------------------------------------------------------- the rules pages
def _overlay(card: dict, copy: dict | None, full=False) -> dict:
    if not copy:
        return card
    out = {**card, "yours": True}
    if copy.get("weight") is not None:
        out["weight"] = copy["weight"]
        out["weight_studio"] = card.get("weight")
    if copy.get("off"):
        out["off"] = True
    if copy.get("values"):
        out["values_yours"] = copy["values"]
        if full:
            def put(lst):
                return [{**v, **{k: copy["values"][v["id"]][k] for k in ("op", "n", "unit") if copy["values"][v["id"]].get(k) not in (None, "")}, "yours": True}
                        if isinstance(v, dict) and v.get("id") in copy["values"] else v for v in lst]
            if isinstance(card.get("values"), list):
                out["values"] = put(card["values"])
            if isinstance((card.get("source") or {}).get("values"), list):      # the rule page reads its figures from the source of the rule
                out["source"] = {**card["source"], "values": put(card["source"]["values"])}
    for k, v in (copy.get("words") or {}).items():
        out[k] = v
    return out


def list_body(request) -> dict:
    body = json.loads(service.rules_body())
    rows = _rows(request)
    body["rules"] = [{**_overlay(c, rows.get(c.get("id"))), "account": True} for c in body["rules"]] + \
                    [{**_mine_card(k, v), "account": True} for k, v in sorted(rows.items(), key=lambda kv: kv[0]) if MINE_ID.match(k) and v.get("mine")]
    return body


def get_rule(request, rid: str) -> dict:
    if MINE_ID.match(rid):
        c = accountdb.get(request, "rule", rid)
        if not c:
            raise StudioError(f"There is no rule '{rid}'. List them with list_rules.", 404)
        return {**_mine_card(rid, c, full=True), "account": True}
    return {**_overlay(service.rule_get(rid), accountdb.get(request, "rule", rid), full=True), "account": True}


# ---------------------------------------------------------------- the readings of the person
def _acting(rows: dict) -> dict:
    return {k: v for k, v in rows.items() if not MINE_ID.match(k) and (v.get("off") or v.get("weight") is not None)}


def limits_context(limits: dict):
    """engine/overrides.use(limits): the limits hold inside the block, in this request only. The engine is read when it is first needed."""
    from engine import overrides
    return overrides.use(limits)


async def reading_limits(request) -> dict:
    """The limits of the person for a reading they start; nothing for a visitor."""
    return await asyncio.to_thread(limits_for, request) if signed(request) else {}


def limits_for(request) -> dict:
    """{rule: {value id: (low, high)}} from the person's copies; what a value cannot be read as is left out."""
    from engine.overrides import as_limit
    out: dict = {}
    for rid, c in _rows(request).items():
        for vid, v in (c.get("values") or {}).items():
            got = as_limit(rid, vid, v.get("n")) if isinstance(v, dict) else None
            if got is not None:
                out.setdefault(rid, {})[vid] = got
    return out


def _profile(pid, acting: dict):
    eng = taste._engine()
    if eng is None:
        return None
    prof = taste.person_profile(pid) if pid and taste.uses(pid) else None
    weights = dict((prof or {}).get("weights") or eng.default_weights())
    gains = dict((prof or {}).get("gains") or {})
    for rid, c in acting.items():
        if c.get("off"):
            weights[rid] = 0
            gains[rid] = 0.0
        elif c.get("weight") is not None:
            weights[rid] = c["weight"]
    return {**(prof or {}), "weights": weights, "gains": gains}


def _apply(a: dict, acting: dict, pid) -> dict:
    if not isinstance(a, dict) or not a.get("verdicts"):
        return a
    profile = _profile(pid, acting)
    if profile is None:
        return a
    s = taste._score(a, profile)
    off = {k for k, c in acting.items() if c.get("off")}
    out = dict(a)
    if s is not None:
        out["score"], out["score_mine"], out["score_by"] = s, True, "mine"
    if off:
        out["verdicts"] = {k: v for k, v in a["verdicts"].items() if k not in off}
        kept = []
        for i in a.get("improvements") or []:
            left = [r for r in i.get("rules") or [] if r not in off]
            if left or not i.get("rules"):
                kept.append({**i, "rules": left} if len(left) != len(i.get("rules") or []) else i)
        out["improvements"] = kept
        ids = {i.get("id") for i in kept}
        out["frames"] = [{**f, "improvements": [x for x in f["improvements"] if x in ids]} if isinstance(f.get("improvements"), list) else f for f in a.get("frames") or []]
    return out


def decorate(request, a: dict) -> dict:
    """The reading as the person sees it: their weights and rules switched off on top of the Tune weights."""
    if not signed(request):
        return a
    acting = _acting(_rows(request))
    return _apply(a, acting, taste.person_for(request)) if acting else a


def decorate_list(request, rows: list) -> list:
    if not signed(request):
        return rows
    acting = _acting(_rows(request))
    if not acting:
        return rows
    from . import store
    pid, out = taste.person_for(request), []
    for r in rows:
        full = store.get(r["id"]) if r.get("score") is not None else None
        d = _apply(full, acting, pid) if full else None
        out.append({**r, "score": d["score"]} if d and d.get("score_mine") else r)
    return out


def _child_main():
    """The child process of a check: reads {"draft": {"id", "values": [{"id", "op", "n", "unit"}]}} from stdin and prints each step as {"ev"} and the proof as {"done"}.
    It is the studio's quick clash check (rulesvc/quick.py: the definition of `clash` of the proof, run with `lake env lean` on the BUILT library through the one warm
    copy that rulesvc keeps; nothing is built and nothing is written but a small file in that warm copy) on each changed figure, as the studio's live check does."""
    import time
    from rulesvc import proof as P, quick, read
    req = json.loads(sys.stdin.read())
    draft, root, t0, steps = req["draft"], read.repo(), time.time(), []

    def emit(state, step, text, w=()):
        ev = {"step": step, "state": state, "text": text, "with": list(w), "at": round(time.time() - t0, 1)}
        if state != "run":
            steps.append(ev)
        print(json.dumps({"ev": ev}, ensure_ascii=False), flush=True)

    def done(ok, conflicts=()):
        print(json.dumps({"done": {"ok": ok, "seconds": round(time.time() - t0, 1), "steps": steps, "conflicts": list(conflicts)}}, ensure_ascii=False), flush=True)
    rid, lean = draft["id"], os.path.join(root, "lean")
    emit("run", "write", "Reading your figures against the library.")
    vt = open(os.path.join(lean, "DesignRules", "Values.lean"), encoding="utf-8").read()
    extras, mine = [], []
    for v in draft["values"]:
        info = P._value_info(lean, v["id"])
        m = re.search(r"(?m)^  \| \.%s => \{.*?refines := (?:some \.(\w+)|none)" % re.escape(v["id"]), vt)
        if not info["rules"] or rid not in info["rules"]:
            emit("fail", "write", f"The rule {rid} does not use the number {v['id']}.")
            return done(False)
        if any(float(x) != int(x) for x in v["n"]):
            emit("fail", "numbers", f"The number {v['id']} must be a whole number; use a finer unit.")
            return done(False)
        forms = [[int(x) for x in v["n"]]]
        if forms == info["forms"]:
            continue                                   # the studio's own figure: nothing to prove
        extras.append({"q": info["q"], "scope": info["scope"], "rel": info["rel"], "forms": forms, "unit": info["unit"], "refines": (m.group(1) if m else None), "exclude": [v["id"]]})
        mine.append((v["id"], info, forms))
    emit("pass", "write", f"Your copy of {rid} is written as figures to check.", [rid])
    emit("pass", "numbers", "Every figure is a whole number with its unit.")
    emit("pass", "references", "Every link points to a rule that exists.")
    if not extras:
        emit("pass", "contradictions", "No two rules contradict each other.")
        return done(True)
    emit("run", "contradictions", "Checking that no two rules give different numbers for the same thing.")
    try:
        hits = quick.clashes(root, extras)
    except Exception as e:
        emit("fail", "contradictions", "The check for contradictions could not run: " + str(e)[:200])
        return done(False)
    cards = []
    for (vid, info, forms), clash in zip(mine, hits):
        for other in clash:
            vo = P._value_info(lean, other)
            vm = {"rel": info["rel"], "forms": forms, "unit": info["unit"]}
            others = vo["rules"] or ["?"]
            scope = P.SCOPE_WORDS.get(info["scope"] if info["scope"] != "any" else vo["scope"], "any screen")
            cards.append({"rule": rid, "with": others[0], "also": others[1:],
                          "why": "This says %s; %s says %s. Both set the %s on %s, so both cannot hold." % (P._say(vm, vo["unit"]), others[0], P._say(vo, info["unit"]), P._words(info["q"]), scope)})
    if cards:
        emit("fail", "contradictions", cards[0]["why"], [cards[0]["with"]] + cards[0]["also"])
        return done(False, cards)
    emit("pass", "contradictions", "No two rules contradict each other.")
    done(True)


if __name__ == "__main__":
    _child_main()
