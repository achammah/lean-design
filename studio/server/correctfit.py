"""A person's corrections tune THAT person's weights, and nobody else's.

The rule (tune, pure): for each rule, the points FOR are the faults the person marked with it (Heavy or Disqualifying 2, Clear 1, Light 0.5)
and the points AGAINST are the changes of that rule they marked wrong (1 each). The net is for less against.
  net >= 2  -> the person's weight of the rule is one step above the studio's, at most the highest weight of the rule set;
  net <= -2 -> one step below, at least the lowest weight of the rule set (a rule is never switched off);
  between   -> nothing changes: the weight stays what the Tune fit or the studio gives it.
tuned_profile() hands the result to the one place where a person's weights are built (taste.person_profile), so Tune's weights, a rule copy,
the next readings and the stored readings all follow through the path they already use. An explicit copy of the rule in the account is applied
after it (accountrules._profile) and wins; a Tune fit stays under the tuning.
"""
from __future__ import annotations

import threading

STEP = 1.0
AT = 2.0   # points for, or against, from which a weight moves
_cache: dict = {}
_lock = threading.Lock()


def tune(points_for: dict, wrongs: dict, studio: dict, lo: float, hi: float) -> list[dict]:
    """[{id, from, to, because}] for each rule whose weight moves. Pure: the same figures give the same list."""
    out = []
    for rid in sorted(set(points_for) | set(wrongs)):
        if rid not in studio:
            continue
        pf, pa = float(points_for.get(rid, 0)), float(wrongs.get(rid, 0))
        net = pf - pa
        w = float(studio[rid])
        to = min(hi, w + STEP) if net >= AT else max(lo, w - STEP) if net <= -AT else w
        if to == w:
            continue
        out.append({"id": rid, "from": w, "to": to, "because": f"{pf:g} points of faults marked, {pa:g} changes marked wrong"})
    return out


def _bounds() -> tuple[dict, float, float]:
    from . import service, taste
    studio = {k: float(v) for k, v in (taste.prior().get("weights") or {}).items()}
    library = [float(c.get("weight") or 2) for c in service.rules_list()] or [2.0]
    return studio, min(library), max(library)


def _gather(pid: str) -> tuple[dict, dict]:
    """(points for, wrongs) per rule from every file of the person. Kept until a file of theirs changes."""
    from . import corrections, store, taste
    d = taste._person_dir(pid) / "corrections"
    files = sorted(d.glob("*.json")) if d.is_dir() else []
    stamp = tuple((f.name, f.stat().st_mtime_ns, f.stat().st_size) for f in files)
    with _lock:
        hit = _cache.get(pid)
        if hit and hit[0] == stamp:
            return hit[1]
    pf: dict = {}
    wrongs: dict = {}
    for f in files:
        data = corrections._load(pid, f.stem)
        for x in data["faults"]:
            for r in x.get("rules") or []:
                pf[r["id"]] = pf.get(r["id"], 0.0) + corrections.WEIGHTS.get(r.get("weight"), 1.0)
        if any(v == "wrong" for v in data["verdicts"].values()):
            a = store.get(f.stem) if store.ID_RE.match(f.stem) else None
            by = {str(m.get("id")): m for m in (a or {}).get("improvements") or []}
            for cid, v in data["verdicts"].items():
                if v == "wrong" and cid in by:
                    for rid in set(by[cid].get("rules") or []):
                        wrongs[rid] = wrongs.get(rid, 0) + 1
    with _lock:
        _cache[pid] = (stamp, (pf, wrongs))
    return pf, wrongs


def tuned(pid: str | None) -> list[dict]:
    if not pid:
        return []
    pf, wrongs = _gather(pid)
    if not pf and not wrongs:
        return []
    studio, lo, hi = _bounds()
    return tune(pf, wrongs, studio, lo, hi)


def tuned_profile(pid: str | None, base: dict | None) -> dict | None:
    """The person's profile with the tuning laid over `base` (their Tune fit, or None). With no tuning, `base` as it is."""
    rows = tuned(pid)
    if not rows:
        return base
    weights = dict((base or {}).get("weights") or _bounds()[0])
    for r in rows:
        weights[r["id"]] = r["to"]
    return {**(base or {"gains": {}}), "weights": weights, "usable": True, "tuned": [r["id"] for r in rows]}
