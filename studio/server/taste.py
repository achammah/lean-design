"""Tune: each person's picks between two designs of one set, their Elo order, and the weights fitted on their picks.

Files (data/tune/, never in git): pool.json, pics/, readings.json, house/{picks.jsonl,weights.json},
people/<person>/{picks.jsonl, weights.json, use.json}. <person> is keys.person_id ("own" on a private machine).
A pick is never deleted: an undo is one more line, a reset renames the file with a time stamp.
The fit itself is engine/taste.py (a separate module). It is reached only through `_engine()`; while it is missing the weights stay
the house weights and the state says "fit not available yet".

The routes are a small app mounted at /api/tune (`mount`), so they do not change the route table of the main app.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import random
import re
import secrets as _rnd
import threading
import time
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import accounts, config, keys, owndesigns, personstore
from .errors import StudioError
from .secrets import redact

log = logging.getLogger("server.tune")

# ---- constants (one home each)
START = 30           # picks before the first fit
SETTLED = 200        # picks for "settled"
REPEAT_EVERY = 5     # every fifth pair is one the person already decided, sides swapped
ANY_EVERY = 2        # every second fresh pair is any design of the set not yet met; the others the nearest in rating
REPEAT_GAP = 20      # a pair is repeated only when it was decided at least this many pairs ago
FIT_EVERY = 10       # a fit after every tenth pick from START on
ELO_START, ELO_STEP = 1500.0, 32.0
STEADY_FROM = 40     # the steadiness figure needs this many picks
MOVED = 8            # rows of the table of weights that moved most
FIT_NOT_THERE = "fit not available yet"

_lock = threading.RLock()


# ================================================================== files
def root() -> Path:
    p = config.data_dir() / "tune"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + f".{os.getpid()}.{_rnd.token_hex(3)}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)
    personstore.touched(path, root() / "people")  # a signed-in person's file is mirrored into the account


_cache: dict = {}


def _json_cached(path: Path, default):
    """A JSON file, read again only when it changed."""
    try:
        st = path.stat()
    except OSError:
        return default
    key = (st.st_mtime_ns, st.st_size)
    hit = _cache.get(path)
    if hit and hit[0] == key:
        return hit[1]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default
    _cache[path] = (key, data)
    return data


SEED = Path(__file__).resolve().parent.parent / "tune" / "seed"  # the studio's own 24 designs: read only, in git


def source() -> Path:
    """The folder of pool.json, pics/ and readings.json: the data folder's when it holds a pool, else, online (STUDIO_PUBLIC=1), the seed (never written)."""
    from . import public
    d = root()
    return d if (d / "pool.json").is_file() or not public.enabled() or not (SEED / "pool.json").is_file() else SEED


def pool(pid: str | None = None) -> dict:
    """For a signed-in person (pid) the set "Your designs" is added when they hold 2 of their own designs (owndesigns.py).
    {"designs": {id: design}, "sets": [{id, name, count}], "by_set": {set id: [design id, ...]}} in file order."""
    raw = _json_cached(source() / "pool.json", {})
    designs = {d["id"]: d for d in (raw.get("designs") or []) if isinstance(d, dict) and d.get("id") and d.get("set")}
    by_set: dict = {}
    for i, d in designs.items():
        by_set.setdefault(d["set"], []).append(i)
    names = {s["id"]: s for s in (raw.get("sets") or []) if isinstance(s, dict) and s.get("id")}
    order = [s for s in names if s in by_set] + [s for s in by_set if s not in names]
    sets = [{"id": s, "name": (names.get(s) or {}).get("name") or s, "count": len(by_set[s]), "closed": bool((names.get(s) or {}).get("closed"))} for s in order]
    sets = [x for x in sets if not x["closed"]] + [x for x in sets if x["closed"]]  # a closed set is listed last
    return owndesigns.merge_pool(pid, {"designs": designs, "sets": sets, "by_set": by_set})


def readings(pid: str | None = None) -> dict:
    r = _json_cached(source() / "readings.json", {})
    return owndesigns.merge_readings(pid, r if isinstance(r, dict) else {})


def _person_dir(pid: str) -> Path:
    assert re.fullmatch(r"[a-f0-9]{64}|own", pid)
    d = root() / "people" / pid
    d.mkdir(parents=True, exist_ok=True)
    return d


def _stamp() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def read_lines(path: Path) -> list[dict]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return []
    out = []
    for x in text.splitlines():
        if x.strip():
            try:
                out.append(json.loads(x))
            except ValueError:
                continue  # a torn last line is skipped, never fatal
    return out


def _append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    personstore.touched(path, root() / "people")


def _in_time_order(lines: list[dict]) -> list[dict]:
    """The lines in the order of their own time "at" (a stable sort: lines of the same time keep their order in the file). A line with no time
    takes the time of the line before it (the first one: the earliest). The file is not reordered: this is the order of the READ. A rebuild of
    a person's folder from the account appends the older stored lines after the lines the disk wrote since; the read puts them back in time."""
    keyed, last = [], ""
    for i, r in enumerate(lines):
        at = r.get("at") if isinstance(r, dict) else None
        at = at if isinstance(at, str) and at else last
        last = at
        keyed.append((at, i, r))
    keyed.sort(key=lambda t: (t[0], t[1]))
    return [r for _, _, r in keyed]


def kept(lines: list[dict]) -> list[dict]:
    """The picks that stand: an undo line removes the last standing pick (the lines are taken in the order of their time)."""
    out: list[dict] = []
    for r in _in_time_order(lines):
        if r.get("undo"):
            if out:
                out.pop()
        elif "a" in r and "b" in r:
            out.append(r)
    return out


def person_picks(pid: str) -> list[dict]:
    return kept(read_lines(_person_dir(pid) / "picks.jsonl"))


def house_picks() -> list[dict]:
    return kept(read_lines(root() / "house" / "picks.jsonl"))


def _fitted(w) -> dict | None:
    return w if isinstance(w, dict) and w.get("weights") is not None else None


def usable(w: dict | None) -> bool:
    """A profile is applied only when the fit says it is usable (its "usable" is true)."""
    return bool(w) and w.get("usable") is True


def house_fitted() -> dict | None:
    """The house weights as written, usable or not."""
    return _fitted(_json_cached(root() / "house" / "weights.json", None))


def person_fitted(pid: str) -> dict | None:
    return _fitted(_json_cached(_person_dir(pid) / "weights.json", None))


def house_profile() -> dict | None:
    w = house_fitted()
    return w if usable(w) else None


def person_profile(pid: str) -> dict | None:
    w = person_fitted(pid)
    from . import correctfit
    return correctfit.tuned_profile(pid, w if usable(w) else None)  # the person's corrections tune their weights on top of the fit


def uses(pid: str) -> bool:
    """On by itself once a fit exists; the person can turn it off (and on again)."""
    u = _json_cached(_person_dir(pid) / "use.json", None)
    if isinstance(u, dict) and isinstance(u.get("on"), bool):
        return u["on"]
    return person_profile(pid) is not None


# ================================================================== the engine, through one seam
def _engine():
    """engine.taste (fit, score) or None while it is not there."""
    try:
        import engine.taste as t
        return t if hasattr(t, "fit") and hasattr(t, "score") else None
    except Exception as e:  # missing module, or a broken one: the weights stay the house weights
        log.info("engine.taste is not usable: %s", redact(repr(e)))
        return None


def _judged() -> set | None:
    """The rules the engine can judge (the ones with an entry in its data), or None while the engine is not there. A rule outside this set has no
    verdict in any reading, so it takes no part in a fit or a score and stands in no list of weights."""
    e = _engine()
    try:
        return set(e.default_weights()) if e is not None else None
    except Exception as ex:
        log.info("the rules of the engine are not known: %s", redact(repr(ex)))
        return None


def _default_prior() -> dict:
    """The house weights when nothing was fitted on the operator's picks: the weight of each rule as the library gives it, for the rules the engine can judge."""
    try:
        from . import service
        judged = _judged()
        return {"weights": {c["id"]: float(c.get("weight") or 2) for c in service.rules_list() if judged is None or c["id"] in judged}, "gains": {}}
    except Exception:
        return {"weights": {}, "gains": {}}


def prior() -> dict:
    return house_profile() or _default_prior()


def _score(reading: dict, profile: dict | None):
    e = _engine()
    if e is None:
        return None
    try:
        return e.score(reading, profile)
    except Exception as ex:
        log.warning("score under a profile failed: %s", redact(repr(ex)))
        return None


def house_score(reading: dict):
    """A reading's score under the house weights: the stored score unless the operator's weights were fitted."""
    hp = house_profile()
    if hp is not None:
        s = _score(reading, hp)
        if s is not None:
            return s
    return reading.get("score")


# ================================================================== Elo, pairing, agreement (port of the first game)
def standing(P: list[dict], designs: dict):
    """(rating, games, wins, met) replayed in file order. A skip moves nothing; a pick across two sets moves nothing."""
    rating = {i: ELO_START for i in designs}
    games = {i: 0 for i in designs}
    wins = {i: 0 for i in designs}
    met = {i: set() for i in designs}
    for r in P:
        a, b, w = r["a"], r["b"], r.get("winner")
        if a not in designs or b not in designs:
            continue
        met[a].add(b)
        met[b].add(a)
        if w not in (a, b) or designs[a]["set"] != designs[b]["set"]:
            continue
        ea = 1 / (1 + 10 ** ((rating[b] - rating[a]) / 400))
        sa = 1.0 if w == a else 0.0
        rating[a] += ELO_STEP * (sa - ea)
        rating[b] += ELO_STEP * ((1 - sa) - (1 - ea))
        games[a] += 1
        games[b] += 1
        wins[w] += 1
    return rating, games, wins, met


def repeats(P: list[dict], designs: dict):
    """(pairs already asked twice, pairs decided once inside one set, oldest first)."""
    seen, twice, first = {}, set(), []
    for n, r in enumerate(P):
        a, b, w = r["a"], r["b"], r.get("winner")
        key = frozenset((a, b))
        if key in seen:
            twice.add(key)
        elif w in (a, b) and a in designs and b in designs and designs[a]["set"] == designs[b]["set"]:
            seen[key] = n
            first.append((n, a, b))
        else:
            seen[key] = n
    return twice, first


def next_pair(P: list[dict], p: dict, set_id: str | None = None):
    """(pair of design ids, is a repeat) or (None, False) when the set has no pair left. The same picks give the same pair."""
    designs = p["designs"]
    closed = {x["id"] for x in p["sets"] if x["closed"]}  # a closed set keeps its designs and picks but is never served
    pool_ids = [i for s, ids in p["by_set"].items() if s not in closed and (set_id is None or s == set_id) and len(ids) >= 2 for i in ids]
    if not pool_ids:
        return None, False
    rating, games, _, met = standing(P, designs)
    rnd = random.Random(len(P) * 7919 + 17)
    n = len(P)
    if n % REPEAT_EVERY == REPEAT_EVERY - 1:
        twice, first = repeats(P, designs)
        for k, a, b in first:
            if designs[a]["set"] not in closed and (set_id is None or designs[a]["set"] == set_id) and frozenset((a, b)) not in twice and n - k >= REPEAT_GAP:
                return [b, a], True
    order = sorted(pool_ids, key=lambda i: (games[i], rnd.random()))
    for a in order:
        same = [b for b in p["by_set"][designs[a]["set"]] if b != a and b not in met[a]]
        if not same:
            continue
        low = min(games[b] for b in same)
        if n % ANY_EVERY == 0:  # any design of the set not yet met, whatever its rating
            few = [b for b in same if games[b] <= low + 1]
            b = few[rnd.randrange(len(few))]
        else:  # the nearest in rating, a design with fewer games before one with many
            near = sorted(same, key=lambda b: (abs(rating[b] - rating[a]) + 40 * (games[b] - low), rnd.random()))
            b = near[rnd.randrange(min(3, len(near)))]
        pair = [a, b]
        rnd.shuffle(pair)
        return pair, False
    return None, False


def agreement(P: list[dict]) -> dict:
    """How often a pair that was asked again got the same pick."""
    first, same, n = {}, 0, 0
    for r in P:
        a, b, w = r["a"], r["b"], r.get("winner")
        if w not in (a, b):
            continue
        key = frozenset((a, b))
        if key in first:
            n += 1
            same += first[key] == w
        else:
            first[key] = w
    return {"repeats": n, "same": same}


def _ranks(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def _spearman(x: list[float], y: list[float]):
    rx, ry = _ranks(x), _ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    if sxx == 0 or syy == 0:
        return None
    return sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / (sxx * syy) ** 0.5


def steady(P: list[dict], p: dict, ids: list[str], rounds: int = 20):
    """Mean rank agreement (Spearman) of the Elo orders of two random halves of the picks; None under STEADY_FROM picks."""
    decided = [r for r in P if r.get("winner") in (r["a"], r["b"]) and r["a"] in p["designs"] and r["b"] in p["designs"]]
    if len(decided) < STEADY_FROM or len(ids) < 2:
        return None
    rnd = random.Random(17)
    vals = []
    for _ in range(rounds):
        idx = list(range(len(decided)))
        rnd.shuffle(idx)
        h1, h2 = sorted(idx[: len(idx) // 2]), sorted(idx[len(idx) // 2:])
        r1 = standing([decided[i] for i in h1], p["designs"])[0]
        r2 = standing([decided[i] for i in h2], p["designs"])[0]
        c = _spearman([r1[i] for i in ids], [r2[i] for i in ids])
        if c is not None:
            vals.append(c)
    return round(sum(vals) / len(vals), 3) if vals else None


# ================================================================== the fit, off the request path
_fits: dict = {}      # person -> thread
_fit_target: dict = {}  # person -> the counted picks the running fit was started on
_fit_error: dict = {}  # person -> last failure text


def _decided_for_fit(P: list[dict], rd: dict) -> list[dict]:
    return [{"a": r["a"], "b": r["b"], "winner": r["winner"]} for r in P if r.get("winner") in (r["a"], r["b"]) and r["a"] in rd and r["b"] in rd]


def _plain(o):
    return o.item() if hasattr(o, "item") else o.tolist() if hasattr(o, "tolist") else str(o)


def dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, default=_plain)


def stored_profile(res: dict, n_picks: int) -> dict:
    """What a fit returned, whole (its curve and any other key stay), with the keys the site reads made certain."""
    return {**res, "weights": res["weights"], "gains": res.get("gains") or {}, "picks": res.get("picks", n_picks),
            "usable": res.get("usable") is True, "why": why_text(res.get("why")), "at": _stamp()}


def _example(e, rd: dict, mine: dict, house: dict | None):
    best = None
    for i, rdg in rd.items():
        try:
            m, h = e.score(rdg, mine), e.score(rdg, house)
        except Exception:
            continue
        if m is None or h is None:
            continue
        if best is None or abs(m - h) > abs(best["mine"] - best["house"]):
            best = {"id": i, "house": round(h), "mine": round(m)}
    return best


def _ino(path: Path):
    try:
        return path.stat().st_ino
    except OSError:
        return None


def run_fit(pid: str) -> bool:
    """Fit this person's weights on their standing picks and write weights.json. A failure keeps the last weights."""
    e = _engine()
    if e is None:
        return False
    try:
        rd = readings(pid)
        ino = _ino(_person_dir(pid) / "picks.jsonl")
        picks = _decided_for_fit(person_picks(pid), rd)
        pr = prior()
        res = e.fit(picks, rd, pr)
        if not isinstance(res, dict) or res.get("weights") is None:
            raise ValueError("the fit gave no weights")
        out = stored_profile(res, len(picks))
        out["example"] = _example(e, rd, out, house_profile())  # scored under the stored profile, curve and all
        with _lock:
            if _ino(_person_dir(pid) / "picks.jsonl") != ino:
                return False  # the picks were set aside while the fit ran: its weights belong to the tuning that was set aside
            if not out["usable"] and usable(person_fitted(pid)):
                # a refit that is not usable never replaces a usable set: the person keeps the weights in use
                log.warning("a refit was not usable (%s); the usable weights fitted on %s picks stay", redact(str(out.get("why")))[:200], person_fitted(pid).get("picks"))
                _fit_error.pop(pid, None)
                return True
            _atomic(_person_dir(pid) / "weights.json", dump(out))
        _fit_error.pop(pid, None)
        return True
    except Exception as ex:
        _fit_error[pid] = redact(str(ex))[:200] or "the fit stopped"
        log.error("the fit of a person failed, the last weights are kept: %s", redact(repr(ex)))
        return False


def _worker(pid: str) -> None:
    try:
        while True:
            n = len(_decided_for_fit(person_picks(pid), readings(pid)))
            _fit_target[pid] = n
            run_fit(pid)
            if len(_decided_for_fit(person_picks(pid), readings(pid))) // FIT_EVERY <= n // FIT_EVERY:
                return
    finally:
        with _lock:
            _fits.pop(pid, None)
            _fit_target.pop(pid, None)


def maybe_fit(pid: str, n_decided: int) -> None:
    if n_decided < START or n_decided % FIT_EVERY or _engine() is None:
        return
    with _lock:
        if pid in _fits:
            return  # a fit is running; its loop looks again when it ends
        t = threading.Thread(target=_worker, args=(pid,), daemon=True)
        _fits[pid] = t
    t.start()


def wait_fits(timeout: float = 30) -> None:
    """For tests and shutdown: wait for the fits that run."""
    end = time.time() + timeout
    while time.time() < end:
        with _lock:
            ts = list(_fits.values())
        if not ts:
            return
        for t in ts:
            t.join(max(0.0, end - time.time()))


# ================================================================== the answers
def _rule_says() -> dict:
    """The plain sentence of each rule, the one the assessment page shows under "The rule"."""
    try:
        from . import service
        return {c["id"]: (c.get("say") or None) for c in service.rules_list()}
    except Exception:
        return {}


def _rule_names() -> dict:
    try:
        from . import service
        return {c["id"]: c.get("title") or c.get("say") or c["id"] for c in service.rules_list()}
    except Exception:
        return {}


def moved(mine: dict, house: dict) -> list[dict]:
    names, says = _rule_names(), _rule_says()
    default = _default_prior()["weights"]
    judged = _judged()
    rows = []
    for kind, key in (("fault", "weights"), ("strength", "gains")):
        m, h = mine.get(key) or {}, house.get(key) or {}
        for rule in set(m) | set(h):
            if judged is not None and rule not in judged:
                continue  # a rule the engine cannot judge moves no score
            a, b = float(m.get(rule, 0) or 0), float(h.get(rule, 0) or 0)
            if a != b:
                rows.append({"rule": rule, "name": names.get(rule, rule), "say": says.get(rule), "kind": kind, "mine": round(a, 3), "house": round(b, 3),
                         "default": round(float(default.get(rule, 0) or 0), 3) if kind == "fault" else 0})
    rows.sort(key=lambda r: -abs(r["mine"] - r["house"]))
    return rows[:MOVED]


def _decided(P):
    return [r for r in P if r.get("winner") in (r["a"], r["b"])]


def why_text(why) -> str | None:
    """The engine's reason as one plain string (it may send a list of sentences)."""
    if isinstance(why, (list, tuple)):
        why = "; ".join(str(x) for x in why if x)
    return str(why) if why else None


def _why(prof: dict) -> str:
    return why_text(prof.get("why")) or "The fitted weights are not usable yet, so the score stays as it was."


def house_state() -> dict:
    h = house_fitted()
    ag = (h or {}).get("agreement") or {}
    return {"picks": len(_decided(house_picks())), "usable": usable(h) if h else None,
            "agreement": {"mine": ag.get("mine"), "prior": ag.get("prior"), "n": ag.get("n", 0)} if h else {"mine": None, "prior": None, "n": 0}}


def weights_table(pid: str) -> list[dict]:
    """Each rule once per kind (fault; strength where a gain exists) with its default, house and personal weight."""
    names, says = _rule_names(), _rule_says()
    default = _default_prior()["weights"]
    hp, mp = house_profile(), person_profile(pid)
    judged = _judged()
    rows = []
    for kind, key in (("fault", "weights"), ("strength", "gains")):
        d = default if kind == "fault" else {}
        h = (hp or {}).get(key) or {}
        m = (mp or {}).get(key) or {}
        for rule in set(d) | set(h) | set(m):
            if judged is not None and rule not in judged:
                continue  # a rule the engine cannot judge has no weight to show
            dv = float(d.get(rule, 0) or 0)
            hv = float(h.get(rule, dv) or 0) if hp else dv
            mv = float(m.get(rule, hv) or 0) if mp else None
            if kind == "strength" and not (dv or hv or mv):
                continue
            rows.append({"rule": rule, "name": names.get(rule, rule), "say": says.get(rule), "kind": kind, "default": round(dv, 3), "house": round(hv, 3),
                         "mine": None if mv is None else round(mv, 3)})
    rows.sort(key=lambda r: (-abs((r["mine"] - r["house"]) if r["mine"] is not None else (r["house"] - r["default"])), r["kind"], r["rule"]))
    return rows


def screens(pid: str, prof: dict | None, n: int = 3) -> list[dict]:
    """The person's newest readings, each with the tool's score and the score under their usable weights (null when not usable)."""
    from . import store
    out = []
    for r in store.list_all(20):
        if r.get("score") is None:
            continue
        full = store.get(r["id"])
        if not full:
            continue
        mine = _score(full, prof) if prof is not None and full.get("verdicts") else None
        out.append({"id": r["id"], "name": r.get("screen") or r["id"], "pic": f"/api/assessments/{r['id']}/small.jpg",
                    "score_tool": r.get("score"), "score_mine": mine})
        if len(out) == n:
            break
    return out


def counted(pid: str) -> int:
    """The picks the fit counts: decided, standing, both designs with a reading (what engine.taste.fit counts)."""
    return len(_decided_for_fit(person_picks(pid), readings(pid)))


def example_card(ex):
    """The example is a design of the pool: it gains its picture path, the name of its set and its size."""
    if not isinstance(ex, dict) or not ex.get("id"):
        return ex
    p = pool()
    d = p["designs"].get(ex["id"])
    if not d:
        return ex
    size = d.get("size") or [0, 0]
    sname = next((x["name"] for x in p["sets"] if x["id"] == d["set"]), d["set"])
    return {**ex, "pic": f"/api/tune/pic/{ex['id']}", "set": sname, "w": size[0], "h": size[1]}


def bounds() -> dict:
    """The lowest and highest multiple of its default weight that the fit can give a weight (read from engine.taste)."""
    e = _engine()
    r = getattr(e, "WEIGHT_RANGE", None)
    try:
        return {"weight": [float(r[0]), float(r[1])]} if r else {"weight": None}
    except (TypeError, ValueError, IndexError):
        return {"weight": None}


def state(pid: str) -> dict:
    P = person_picks(pid)
    n = len(_decided(P))
    c = counted(pid)
    prof = person_fitted(pid) if c >= START else None  # as written: the figures show even when the weights are not usable
    ok = usable(prof)
    if c < START:
        fit = {"status": "waiting", "text": f"The fit starts at {START} counted picks; {START - c} to go."}
    elif _engine() is None:
        fit = {"status": "not_available", "text": FIT_NOT_THERE}
    elif pid in _fit_error:
        fit = {"status": "failed", "text": "The last fit failed, so the earlier weights stay. It runs again after the next tenth pick."}
    elif prof is None:
        fit = {"status": "running", "text": "The first fit is running."}
    elif not ok:
        fit = {"status": "unusable", "text": _why(prof)}
    else:
        fit = {"status": "ready", "text": f"Fitted on {prof.get('picks', n)} picks."}
    ag = (prof or {}).get("agreement") or {}
    target = _fit_target.get(pid) if pid in _fits else None
    # the figure belongs to the picks of the stored fit ("picks"); a newer fit for a higher count says so ("refit_for")
    refit_for = target if prof is not None and target is not None and target > (prof.get("picks") or 0) else None
    return {"picks": n, "counted": c, "skips": len(P) - n, "start": START, "settled": SETTLED,
            "agreement": {"mine": ag.get("mine"), "house": ag.get("prior"), "n": ag.get("n", 0), "picks": prof.get("picks")} if prof else {"mine": None, "house": None, "n": 0, "picks": None},
            "refit_for": refit_for, "bounds": bounds(), "next_fit": START if c < START else (c // FIT_EVERY + 1) * FIT_EVERY,
            "self": agreement(P),
            "moved": moved(prof, prior()) if prof else [],
            "example": example_card((prof or {}).get("example")),
            "use": uses(pid) and (prof is None or ok), "fit": fit,
            "house": house_state(), "fitted_on": prof.get("picks") if ok else None, "screens": screens(pid, person_profile(pid)), "usable": ok if prof else None, "why": None if (prof is None or ok) else _why(prof)}


def check_set(set_id: str | None, p: dict) -> str | None:
    if set_id in (None, "", "any"):
        return None
    if set_id not in p["by_set"]:
        raise StudioError(f"There is no set '{set_id}'. List them at /api/tune/sets.", 404)
    return set_id


def sets_answer(pid: str) -> list[dict]:
    p = pool(pid)
    got: dict = {}
    for r in _decided(person_picks(pid)):
        d = p["designs"].get(r["a"])
        if d:
            got[d["set"]] = got.get(d["set"], 0) + 1
    return [{**s, "picks": got.get(s["id"], 0)} for s in p["sets"]]


def view(i: str, p: dict) -> dict:
    d = p["designs"][i]
    size = d.get("size") or [0, 0]
    return {"id": i, "w": size[0], "h": size[1], "pic": f"/api/tune/pic/{i}"}


def next_answer(pid: str, set_id: str | None) -> dict:
    p = pool(pid)
    s = check_set(set_id, p)
    pair, rep = next_pair(person_picks(pid), p, s)
    if pair is None:
        return {"pair": None, "set": None, "repeat": False,
                "message": ("This set is closed: its designs are not compared any more. Pick another set." if s and any(x["id"] == s and x["closed"] for x in p["sets"])
                              else "No pair is left in this set. Pick another set, or come back when more designs are added.")}
    sid = p["designs"][pair[0]]["set"]
    name = next(x["name"] for x in p["sets"] if x["id"] == sid)
    return {"pair": [view(i, p) for i in pair], "set": {"id": sid, "name": name}, "repeat": rep}


def pick(pid: str, body: dict) -> dict:
    p = pool(pid)
    a, b, w = body.get("a"), body.get("b"), body.get("winner")
    if a not in p["designs"] or b not in p["designs"] or a == b:
        raise StudioError("A pick names two different designs of the pool. Ask GET /api/tune/next for a pair.", 400)
    if p["designs"][a]["set"] != p["designs"][b]["set"]:
        raise StudioError("Those two designs are not of one set. A pick compares two designs of the same set.", 400)
    if w is not None and w not in (a, b):
        raise StudioError("The winner must be 'a' or 'b' of the pick, or null to skip the pair.", 400)
    try:
        ms = max(0, min(int(body.get("ms") or 0), 3_600_000))
    except (TypeError, ValueError):
        ms = 0
    row = {"a": a, "b": b, "winner": w, "ms": ms, "at": _stamp(), "set": p["designs"][a]["set"]}
    with _lock:
        _append(_person_dir(pid) / "picks.jsonl", row)
    rd = readings(pid)
    if w is not None and a in rd and b in rd:  # only a pick the fit counts can start a fit
        maybe_fit(pid, counted(pid))

    sa, sb = (rd.get(a) or {}).get("score"), (rd.get(b) or {}).get("score")
    ha, hb = (house_score(rd[a]) if a in rd else None), (house_score(rd[b]) if b in rd else None)
    sa, sb = (ha if ha is not None else sa), (hb if hb is not None else sb)
    prefers = None
    if sa is not None and sb is not None and sa != sb:
        prefers = a if sa > sb else b
    return {"state": state(pid), "reveal": {"a": sa, "b": sb, "tool_prefers": prefers}}


def undo(pid: str) -> dict:
    with _lock:
        if person_picks(pid):
            _append(_person_dir(pid) / "picks.jsonl", {"undo": True, "at": _stamp()})
    return {"state": state(pid)}


def set_use(pid: str, body: dict) -> dict:
    if not isinstance(body.get("on"), bool):
        raise StudioError('Send {"on": true} or {"on": false}.', 400)
    prof = person_fitted(pid)
    if body["on"] and prof is not None and not usable(prof):
        raise StudioError("Your weights cannot be used yet: " + _why(prof), 409)
    with _lock:
        _atomic(_person_dir(pid) / "use.json", json.dumps({"on": body["on"], "at": _stamp()}))
    return {"state": state(pid), "use": body["on"]}


def ranking(pid: str, set_id: str | None) -> dict:
    p = pool(pid)
    s = check_set(set_id, p)
    ids = [i for i, d in p["designs"].items() if s is None or d["set"] == s]
    P = [r for r in person_picks(pid) if r["a"] in p["designs"] and (s is None or p["designs"][r["a"]]["set"] == s)]
    rating, games, wins, _ = standing(P, p["designs"])
    rows = sorted(ids, key=lambda i: -rating[i])
    return {"designs": [{"id": i, "rating": round(rating[i]), "games": games[i], "wins": wins[i]} for i in rows],
            "steady": steady(P, p, ids)}


# ---- the tunings of a person: the current one and every one set aside (picks-<id>.jsonl, weights-<id>.json, use-<id>.json, tuning-<id>.json)
CURRENT = "current"
NAME_MAX = 40
_PARTS = (("picks", "jsonl"), ("weights", "json"), ("use", "json"), ("tuning", "json"))  # tuning.json holds the name
_ID_RE = re.compile(r"^\d{8}-\d{6}(-\d+)?$")


def _file(d: Path, stem: str, ext: str, tid: str | None = None) -> Path:
    return d / (f"{stem}.{ext}" if tid is None else f"{stem}-{tid}.{ext}")


def _new_id(d: Path) -> str:
    """A time stamp that no file of this person uses yet: two calls in one second get two ids."""
    base, k = time.strftime("%Y%m%d-%H%M%S"), 1
    tid = base
    while any(_file(d, st, ex, tid).exists() for st, ex in _PARTS):
        k += 1
        tid = f"{base}-{k}"
    return tid


def _set_aside(d: Path) -> str | None:
    """Rename the current picks, weights, use switch and name under one new id. Nothing is deleted or overwritten."""
    if not any(_file(d, st, ex).is_file() for st, ex in _PARTS):
        return None
    tid = _new_id(d)
    for st, ex in _PARTS:
        f = _file(d, st, ex)
        if f.is_file():
            os.replace(f, _file(d, st, ex, tid))
    personstore.touched(d, root() / "people")
    return tid


def _archive_ids(d: Path) -> list[str]:
    ids = set()
    for st, ex in _PARTS[:2]:
        for f in d.glob(f"{st}-*.{ex}"):
            tid = f.name[len(st) + 1: -(len(ex) + 1)]
            if _ID_RE.match(tid):
                ids.add(tid)

    def key(t):
        return (t[:15], int(t[16:]) if len(t) > 15 else 1)
    return sorted(ids, key=key, reverse=True)


def _tuning_item(d: Path, tid: str | None) -> dict:
    P = kept(read_lines(_file(d, "picks", "jsonl", tid)))
    w = _fitted(_read_json(_file(d, "weights", "json", tid)))
    nm = _read_json(_file(d, "tuning", "json", tid))
    ag = (w or {}).get("agreement")
    at = None
    if tid:
        t = tid[:15]
        try:  # the stamp is the server's clock: say its zone, so that a browser shows the time in the visitor's own zone
            at = datetime.strptime(t, "%Y%m%d-%H%M%S").astimezone().isoformat(timespec="seconds")
        except ValueError:
            at = None
    return {"id": tid or CURRENT, "at": at, "picks": len(_decided(P)), "usable": usable(w) if w else None,
            "agreement": {"mine": ag.get("mine"), "prior": ag.get("prior"), "n": ag.get("n", 0)} if isinstance(ag, dict) else None,
            "name": nm.get("name") if isinstance(nm, dict) else None}


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def tunings(pid: str) -> list[dict]:
    """The current tuning first, then every one set aside, newest first. Only this person's folder is read."""
    d = _person_dir(pid)
    return [_tuning_item(d, None)] + [_tuning_item(d, t) for t in _archive_ids(d)]


def _check_id(d: Path, tid: str) -> str | None:
    if tid == CURRENT:
        return None
    if not _ID_RE.match(tid) or tid not in _archive_ids(d):
        raise StudioError(f"You have no earlier tuning '{tid}'. List yours at /api/tune/tunings.", 404)
    return tid


def use_tuning(pid: str, tid: str) -> dict:
    """Make an earlier tuning the current one: the current files are first set aside under a new id, as reset does."""
    with _lock:
        d = _person_dir(pid)
        if _check_id(d, tid) is None:
            raise StudioError("That is already your current tuning. Choose an earlier one from the list.", 400)
        new = _set_aside(d)
        for st, ex in _PARTS:
            f = _file(d, st, ex, tid)
            if f.is_file():
                os.replace(f, _file(d, st, ex))
        personstore.touched(d, root() / "people")
        _fit_error.pop(pid, None)
    return {"state": state(pid), "kept_as": f"picks-{new}.jsonl" if new and _file(d, "picks", "jsonl", new).is_file() else None}


def name_tuning(pid: str, tid: str, body: dict) -> dict:
    name = body.get("name")
    if not isinstance(name, str):
        raise StudioError('Send {"name": "a short name"}; at most 40 characters.', 400)
    name = " ".join(name.split())
    if len(name) > NAME_MAX:
        raise StudioError(f"A name has at most {NAME_MAX} characters; this one has {len(name)}.", 400)
    with _lock:
        d = _person_dir(pid)
        t = _check_id(d, tid)
        f = _file(d, "tuning", "json", t)
        if name:
            _atomic(f, json.dumps({"name": name}, ensure_ascii=False))
        elif f.is_file():
            os.replace(f, _file(d, "tuning", "json", _new_id(d)))  # an emptied name is set aside, never deleted
            personstore.touched(d, root() / "people")
    return _tuning_item(d, t)


def reset(pid: str) -> dict:
    """The picks file, the weights and the use switch are renamed with one time stamp, never deleted: the person is back on the house weights."""
    with _lock:
        d = _person_dir(pid)
        tid = _set_aside(d)
        _fit_error.pop(pid, None)
    return {"state": state(pid), "kept_as": f"picks-{tid}.jsonl" if tid and _file(d, "picks", "jsonl", tid).is_file() else None}


# ================================================================== a reading under the person's weights
def person_for(request: Request) -> str | None:
    """The person of a call, or None on a shared server for a browser that has no cookie yet (it is not made here).
    A signed-in person (on a shared server) is the person of their account, the same in every browser; a visitor is the cookie's person."""
    account = accounts.current(request)
    if account and not config.local_mode():
        pid = personstore.person_of(account["id"])
        personstore.bind(pid, request, root() / "people" / pid)  # keeps the sign-in for the mirror; the first request of a process rebuilds the folder
        return pid
    return keys.person_id(keys.parse_cookies(request.headers.get("cookie", "")))


def has_tuned(pid: str | None) -> bool:
    """The person has picks (current or set aside)."""
    if not pid:
        return False
    d = _person_dir(pid)
    return bool(person_picks(pid)) or any(d.glob("picks-*.jsonl"))


def _points_under(e, a: dict, prof: dict) -> dict:
    """The reading with the points of each change (and of the possible ones) under the person's weights, ordered by them."""
    pts = getattr(e, "points", None)
    if pts is None:
        return a
    out = dict(a)
    for key in ("improvements", "possible"):
        rows = []
        for m in a.get(key) or []:
            try:
                p = round(float(pts(a, m.get("rules") or [], prof)), 1)
            except Exception as ex:
                log.warning("points under a profile failed: %s", redact(repr(ex)))
                return a
            rows.append({**m, "points": p, "points_tool": m.get("points")})
        if key == "improvements":
            rows = [r for _, r in sorted(enumerate(rows), key=lambda t: (-(t[1].get("points") or 0), t[0]))]
            rows = [{**r, "rank": k + 1} for k, r in enumerate(rows)]
        out[key] = rows
    return out


def moved_by(e, a: dict, prof: dict, n: int = 2) -> list[dict]:
    """The rules whose change of weight moved the score of this reading most, each alone against the tool's weights (computed)."""
    names = _rule_names()
    exact = getattr(e, "exact", None) or e.score
    dflt = dict(getattr(e, "default_weights", lambda: {})())
    base = {**prof, "weights": dflt, "gains": {}}
    s0 = exact(a, base)
    if s0 is None:
        return []
    rows = []
    for r, v in (a.get("verdicts") or {}).items():
        w = (prof.get("weights") or {}).get(r)
        g = (prof.get("gains") or {}).get(r)
        d = 0.0
        if w is not None and w != dflt.get(r):
            d += (exact(a, {**base, "weights": {**dflt, r: w}}) or s0) - s0
        if g:
            d += (exact(a, {**base, "gains": {r: g}}) or s0) - s0
        if abs(d) >= 0.05:
            rows.append({"rule": r, "name": names.get(r, r), "delta": round(d, 1)})
    rows.sort(key=lambda x: (-abs(x["delta"]), x["rule"]))
    return rows[:n]


def decorate(a: dict, pid: str | None) -> dict:
    """A reading gains score_house and, when this person uses their weights, `score` under them, the points of its changes under them
    and the two rules that moved the score most. `tuned` is true when the person has picks and no taste on. Nothing is called again."""
    if not isinstance(a, dict) or "score" not in a:
        return a
    out = dict(a)
    out["score_house"] = house_score(a) if a.get("verdicts") else a.get("score")
    out["score_tool"], out["score_by"] = a.get("score"), "tool"
    out["tuned"] = False
    if pid and a.get("verdicts") and uses(pid):
        prof = person_profile(pid)
        if prof is not None:
            s = _score(a, prof)
            if s is not None:
                out = _points_under(_engine(), out, prof)
                out["score"] = s
                out["score_mine"] = True
                out["score_by"] = "mine"
                if s != a.get("score"):
                    try:
                        out["moved_by"] = moved_by(_engine(), a, prof)
                    except Exception as ex:
                        log.warning("moved_by failed: %s", redact(repr(ex)))
    if out["score_by"] == "tool" and has_tuned(pid):
        out["tuned"] = True
    return out


def decorate_list(rows: list[dict], pid: str | None) -> list[dict]:
    """The same for the list. The index holds no verdicts, so a result file is opened only when a score under a profile is due."""
    mine = bool(pid) and uses(pid) and person_profile(pid) is not None
    hp = house_profile() is not None
    tuned = has_tuned(pid)
    if not mine and not hp:
        return [{**r, "score_house": r.get("score"), "score_tool": r.get("score"), "score_by": "tool", "tuned": tuned} for r in rows]
    from . import store
    out = []
    for r in rows:
        full = store.get(r["id"]) if r.get("score") is not None else None
        d = decorate(full, pid) if full else None
        out.append({**r, "score_house": d["score_house"] if d else r.get("score"), "score_tool": r.get("score"),
                    "score_by": "mine" if d and d.get("score_mine") else "tool", "tuned": bool(d["tuned"]) if d else tuned,
                    **({"score": d["score"]} if d and d.get("score_mine") else {})})
    return out


# ================================================================== the routes (a small app, mounted at /api/tune)
def _new_cookie(request: Request, response: Response) -> str:
    fresh = keys.new_cookie_value()
    response.set_cookie(keys.COOKIE, fresh, httponly=True, samesite="strict", secure=request.url.scheme == "https", path="/", max_age=365 * 24 * 3600)
    return hashlib.sha256(fresh.encode()).hexdigest()


def build_app() -> FastAPI:
    app = FastAPI(title="Tune", docs_url=None, redoc_url=None, openapi_url=None)

    @app.exception_handler(StudioError)
    async def _studio(_: Request, e: StudioError):
        return JSONResponse({"error": e.message}, status_code=e.status)

    @app.exception_handler(StarletteHTTPException)
    async def _http(_: Request, e: StarletteHTTPException):
        msg = {404: "Nothing here. Check the address.", 405: "That method is not allowed on this address."}.get(e.status_code, str(e.detail))
        return JSONResponse({"error": msg}, status_code=e.status_code)

    @app.exception_handler(RequestValidationError)
    async def _invalid(_: Request, e: RequestValidationError):
        return JSONResponse({"error": "The request is not valid. Check the body and the parameters."}, status_code=422)

    @app.exception_handler(Exception)
    async def _any(_: Request, e: Exception):
        log.error("unhandled: %s", redact(repr(e)))
        return JSONResponse({"error": "Something failed on the server. Try again; GET /api/health says what is off."}, status_code=500)

    def who(request: Request, response: Response) -> str:
        return person_for(request) or _new_cookie(request, response)

    async def body_of(request: Request) -> dict:
        try:
            b = await request.json()
        except Exception:
            raise StudioError("Send a JSON object as the body.", 400) from None
        if not isinstance(b, dict):
            raise StudioError("Send a JSON object as the body.", 400)
        return b

    @app.get("/sets")
    async def sets(request: Request, response: Response):
        return sets_answer(who(request, response))

    @app.get("/next")
    async def nxt(request: Request, response: Response, set: str | None = None):
        return next_answer(who(request, response), set)

    @app.post("/pick")
    async def do_pick(request: Request, response: Response):
        return pick(who(request, response), await body_of(request))

    @app.post("/undo")
    async def do_undo(request: Request, response: Response):
        return undo(who(request, response))

    @app.get("/state")
    async def get_state(request: Request, response: Response):
        return state(who(request, response))

    @app.put("/use")
    async def put_use(request: Request, response: Response):
        return set_use(who(request, response), await body_of(request))

    @app.get("/ranking")
    async def get_ranking(request: Request, response: Response, set: str | None = None):
        return ranking(who(request, response), set)

    @app.get("/weights")
    async def get_weights(request: Request, response: Response):
        return weights_table(who(request, response))

    @app.get("/tunings")
    async def get_tunings(request: Request, response: Response):
        return tunings(who(request, response))

    @app.post("/tunings/{tid}/use")
    async def post_use_tuning(tid: str, request: Request, response: Response):
        return use_tuning(who(request, response), tid)

    @app.put("/tunings/{tid}")
    async def put_tuning(tid: str, request: Request, response: Response):
        return name_tuning(who(request, response), tid, await body_of(request))

    @app.post("/reset")
    async def do_reset(request: Request, response: Response):
        return reset(who(request, response))

    owndesigns.routes(app)  # /designs: a signed-in person's own designs

    @app.get("/pic/{did}")
    async def pic(did: str, request: Request):
        if did.startswith("own-"):  # a design of a signed-in person: served to that person only
            jpg = owndesigns.picture(person_for(request), did, request)
            if jpg is None:
                raise StudioError(f"There is no picture for '{did}'.", 404)
            return Response(jpg, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=3600"})
        d = pool()["designs"].get(did)
        pics = source() / "pics"
        f = (pics / str(d.get("picture") or "")) if d else None
        if not f or not f.is_file() or f.resolve().parent != pics.resolve():
            raise StudioError(f"There is no picture for '{did}'.", 404)
        return FileResponse(f, media_type="image/jpeg", headers={"Cache-Control": "private, max-age=3600"})

    return app


def mount(app: FastAPI) -> None:
    app.mount("/api/tune", build_app(), name="tune")
