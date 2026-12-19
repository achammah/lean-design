"""Load a pool of designs, their readings and (optionally) the operator's picks into data/tune/.

    python -m server.taste_seed <pool.json> <pics dir> <readings table> [<picks.jsonl>]

pool.json: {"designs": [{"id", "picture", "set", "source", "product", "shape", "size"}], "sets": [{"id", "name", "count"}]}
readings table: JSON, {"<design id>": {"score", "verdicts", "marks"}} or a list of such readings with an "id".
picks.jsonl: the operator's picks, written as the house picks (house/picks.jsonl). With engine/taste.py present and 30 picks or
more, the house weights are fitted on them (house/weights.json); without it they are not written and the command says so.
The folder is data/ of $STUDIO_HOME, as for the server. Nothing is deleted: files already there are replaced by the new load,
the old pool.json, readings.json and house/picks.jsonl are kept beside it under a time stamp.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path

from . import taste


def fail(msg: str):
    print("taste_seed: " + msg, file=sys.stderr)
    raise SystemExit(2)


def _json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        fail(f"{path} could not be read as JSON ({e}).")


def _keep_old(f: Path, stamp: str) -> None:
    if f.is_file():
        os.replace(f, f.with_name(f"{f.stem}-{stamp}{f.suffix}"))


def seed(pool_file: Path, pics_dir: Path, readings_file: Path, picks_file: Path | None = None) -> dict:
    raw = _json(pool_file)
    designs = raw.get("designs") if isinstance(raw, dict) else None
    if not designs:
        fail(f"{pool_file} has no list 'designs'.")
    clean, seen = [], set()
    for d in designs:
        for k in ("id", "picture", "set"):
            if not isinstance(d, dict) or not d.get(k):
                fail(f"a design of {pool_file} has no '{k}': {d if not isinstance(d, dict) else d.get('id')}")
        if d["id"] in seen:
            fail(f"the design id '{d['id']}' appears twice in {pool_file}.")
        seen.add(d["id"])
        if not (pics_dir / d["picture"]).is_file():
            fail(f"the picture '{d['picture']}' of design '{d['id']}' is not in {pics_dir}.")
        if Path(d["picture"]).name != d["picture"]:
            fail(f"the picture '{d['picture']}' must be a file name, not a path.")
        clean.append(d)
    counts: dict = {}
    for d in clean:
        counts[d["set"]] = counts.get(d["set"], 0) + 1
    given = {s["id"]: s for s in (raw.get("sets") or []) if isinstance(s, dict) and s.get("id")}
    sets = [{"id": s, "name": given.get(s, {}).get("name") or s, "count": n, **({"closed": True} if given.get(s, {}).get("closed") else {})} for s, n in counts.items()]

    table = _json(readings_file)
    if isinstance(table, list):
        table = {r["id"]: {k: v for k, v in r.items() if k != "id"} for r in table if isinstance(r, dict) and r.get("id")}
    if not isinstance(table, dict):
        fail(f"{readings_file} must be an object of readings by design id, or a list of readings with an id.")
    missing = [d["id"] for d in clean if d["id"] not in table]

    root = taste.root()
    stamp = time.strftime("%Y%m%d-%H%M%S")
    (root / "pics").mkdir(exist_ok=True)
    for d in clean:
        shutil.copyfile(pics_dir / d["picture"], root / "pics" / d["picture"])
    _keep_old(root / "pool.json", stamp)
    _keep_old(root / "readings.json", stamp)
    taste._atomic(root / "pool.json", json.dumps({"designs": clean, "sets": sets}, ensure_ascii=False))
    taste._atomic(root / "readings.json", json.dumps({k: v for k, v in table.items() if k in seen}, ensure_ascii=False))

    result = {"designs": len(clean), "sets": len(sets), "readings": len(seen) - len(missing), "without_reading": len(missing),
              "house_picks": 0, "dropped_picks": 0, "house_weights": "not written"}
    if picks_file is not None:
        by = {d["id"]: d for d in clean}
        parsed, dropped = [], 0
        try:
            lines = picks_file.read_text(encoding="utf-8").splitlines()
        except OSError as e:
            fail(f"{picks_file} could not be read ({e}).")
        for x in lines:
            if x.strip():
                try:
                    parsed.append(json.loads(x))
                except ValueError:
                    dropped += 1
        rows = []
        for r in taste.kept(parsed):  # the undo lines are applied first, then the picks that cannot count are dropped
            a, b, w = r.get("a"), r.get("b"), r.get("winner")
            if a not in by or b not in by or by[a]["set"] != by[b]["set"] or w not in (a, b, None):
                dropped += 1  # a pick of a design that is not in this pool, or across two sets
                continue
            rows.append({**r, "set": by[a]["set"]})
        (root / "house").mkdir(exist_ok=True)
        _keep_old(root / "house" / "picks.jsonl", stamp)
        taste._atomic(root / "house" / "picks.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
        stand = taste.kept(rows)
        result.update(house_picks=len(stand), dropped_picks=dropped)
        e = taste._engine()
        decided = taste._decided_for_fit(stand, table)
        if e is None:
            result["house_weights"] = taste.FIT_NOT_THERE
        elif len(decided) < taste.START:
            result["house_weights"] = f"not written: {len(decided)} picks, {taste.START} needed"
        else:
            res = e.fit(decided, table, taste._default_prior())
            out = taste.stored_profile(res, len(decided))
            _keep_old(root / "house" / "weights.json", stamp)
            taste._atomic(root / "house" / "weights.json", taste.dump(out))
            result["house_weights"] = "written"
    return result


def main(argv: list[str]) -> int:
    if len(argv) not in (3, 4):
        print(__doc__, file=sys.stderr)
        return 2
    r = seed(Path(argv[0]), Path(argv[1]), Path(argv[2]), Path(argv[3]) if len(argv) == 4 else None)
    print(json.dumps(r, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
