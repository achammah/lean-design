"""A person corrects a reading: faults on boxes of the picture, a verdict on each listed change, the score the design should get.

Everything lives in the person's own folder (taste.py's `people/<person>/`), one file per reading, `corrections/<reading>.json`.
Nothing is written into the reading's own record. Another person sees none of it.

The price of a fault, in points of the score, uses the engine's own functions (engine.score):
  loss of one rule   = loss_of({"v": "broken", "p": 1}, weight * share), share = 0.5 Light, 1 Clear, 2 Heavy, weight = the rule's weight in the library
  loss of the screen = the loss the reading's score stands on (the curve turned round: the score is 100 / (1 + (loss / loss_half) ** steepness))
  points of a fault  = score of the reading, less the curve on that loss plus the fault's loss (the share of each rule is in proportion to its loss)
A weight "disqualifying" costs as heavy and keeps the person's score at 79 or less while such a fault stands (the ceiling lives here, the engine is untouched).
The person's score is the tool's score, less the points of the faults, plus the points of the changes marked wrong, kept between 0 and 100:
the figures on the page add up. A fault is priced on the reading as the tool found it, so two faults cost the sum of their prices."""
from __future__ import annotations

import json
import logging
import threading
import time
from pathlib import Path

from . import config, ctx, keys, ports, public, service, store, taste
from .secrets import redact
from .errors import StudioError

WEIGHTS = {"light": 0.5, "clear": 1.0, "heavy": 2.0, "disqualifying": 2.0}
CEILING = 79.0   # while a fault with the weight "disqualifying" stands, the person's score cannot pass this
VERDICTS = ("right", "wrong")
MAX_BOXES, MAX_FAULTS, MAX_WORDS, MAX_WHY = 20, 200, 300, 1000
SCORE_SAID = "Type the score the design should get as a number from 0 to 100."
WHY_SAID = "Write the words on the score in 1,000 characters or fewer."
_lock = threading.RLock()


# ---------------------------------------------------------------- the engine, called and never edited
def _scoring():
    from engine import score
    return score


def _loss_of_score(s: float) -> float:
    """The loss the engine's curve turns into the score `s`: the curve turned round."""
    c = _scoring().CALIBRATION
    if s >= 100:
        return 0.0
    return c["loss_half"] * (100.0 / max(s, 0.01) - 1.0) ** (1.0 / c["steepness"])


def _rule_weights() -> dict:
    return {c["id"]: int(c.get("weight") or 2) for c in service.rules_list()}


def _price(tool: float, rules: list[dict], weights: dict) -> list[float]:
    """Points of each rule of one fault, one decimal, adding up to the points of the fault."""
    sc = _scoring()
    loss = [sc.loss_of({"v": "broken", "p": 1.0}, weights.get(r["id"], 2) * WEIGHTS[r["weight"]]) for r in rules]
    if not rules or sum(loss) <= 0:
        return [0.0 for _ in rules]
    total = max(0.0, tool - sc.curve(_loss_of_score(tool) + sum(loss)))
    return sc.round_points([total * x / sum(loss) for x in loss])


# ---------------------------------------------------------------- the file of one person and one reading
def _path(pid: str, aid: str) -> Path:
    d = taste._person_dir(pid) / "corrections"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{aid}.json"


def _load(pid: str, aid: str) -> dict:
    p = _path(pid, aid)
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(d, dict):
            return {"faults": d.get("faults") or [], "verdicts": d.get("verdicts") or {}, "typed": d.get("typed"), "why": d.get("why"), "next": int(d.get("next") or 1), "updated": d.get("updated")}
    except (OSError, ValueError):
        pass
    return {"faults": [], "verdicts": {}, "typed": None, "why": None, "next": 1, "updated": None}


def _save(pid: str, aid: str, d: dict) -> None:
    d["updated"] = time.strftime("%Y-%m-%d")
    taste._atomic(_path(pid, aid), json.dumps(d, ensure_ascii=False, indent=1))


# ---------------------------------------------------------------- the reading
def _reading(aid: str) -> dict:
    a = service.get_assessment(aid)
    if not isinstance(a.get("score"), (int, float)) or not a.get("size"):
        raise StudioError("This reading has no score or no picture size, so it cannot be corrected.", 409)
    return a


def _tops(a: dict) -> list[tuple[str, list]]:
    """The parts the tool found, named as the page names them (a second one of the same name is numbered)."""
    seen, out = {}, []
    for f in a.get("frames") or []:
        if f.get("parent") is None and f.get("box"):
            seen[f["name"]] = seen.get(f["name"], 0) + 1
            out.append((f["name"] if seen[f["name"]] == 1 else f"{f['name']} {seen[f['name']]}", f["box"]))
    return out


def _parts(a: dict, boxes: list) -> list[str]:
    W, H = a["size"]
    names = []
    for b in boxes:
        fb = [b[0] / W, b[1] / H, b[2] / W, b[3] / H]
        area = max(1e-9, (fb[2] - fb[0]) * (fb[3] - fb[1]))
        best = None
        for n, g in _tops(a):
            i = max(0, min(fb[2], g[2]) - max(fb[0], g[0])) * max(0, min(fb[3], g[3]) - max(fb[1], g[1]))
            ga = (g[2] - g[0]) * (g[3] - g[1])
            if i / area >= .3 and (best is None or ga < best[0]):
                best = (ga, n)
        if best and best[1] not in names:
            names.append(best[1])
    return names


def _changes(a: dict) -> dict:
    return {str(m["id"]): m for m in a.get("improvements") or [] if not m.get("ignored")}


def _rules_by_id() -> dict:
    return {c["id"]: c for c in service.rules_list()}


# ---------------------------------------------------------------- what is asked and answered
def answer(aid: str, pid: str) -> dict:
    a = _reading(aid)
    d = _load(pid, aid)
    tool = float(a["score"])
    book, weights, ch = _rules_by_id(), _rule_weights(), _changes(a)
    faults, cost = [], 0.0
    for f in d["faults"]:
        rules = [r for r in f["rules"] if r["id"] in book]
        pts = _price(tool, rules, weights)
        cost += sum(pts)
        faults.append({"id": f["id"], "day": f["day"], "at": f["at"], "boxes": f["boxes"], "parts": f["parts"], "words": f["words"], "points": round(sum(pts), 1), "disqualifying": any(r["weight"] == "disqualifying" for r in rules),
                       "rules": [{"id": r["id"], "title": book[r["id"]].get("title", r["id"]), "say": book[r["id"]].get("say", ""), "weight": r["weight"], "points": p} for r, p in zip(rules, pts)]})
    back = sum(float(ch[c].get("points") or 0) for c, v in d["verdicts"].items() if v == "wrong" and c in ch)
    person = min(100.0, max(0.0, tool - cost + back))
    capped = any(r["weight"] == "disqualifying" for f in faults for r in f["rules"])
    if capped:
        person = min(person, CEILING)
    return {"id": aid, "size": a["size"], "tool": round(tool, 1), "person": round(person, 1), "typed": d["typed"], "why": d["why"], "faults": faults,
            "verdicts": {c: v for c, v in d["verdicts"].items() if c in ch}, "points_back": round(back, 1), "ceiling": CEILING if capped else None, "tuned": _tuned(pid)}


def _tuned(pid: str) -> list[dict]:
    from . import correctfit
    return correctfit.tuned(pid)


def _box(b, size) -> list[float]:
    W, H = size
    ok = isinstance(b, (list, tuple)) and len(b) == 4 and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in b)
    if not ok:
        raise StudioError("Each box is four numbers in picture pixels: left, top, right, bottom.", 400)
    x0, y0, x1, y1 = (float(v) for v in b)
    if x0 < -0.5 or y0 < -0.5 or x1 > W + 0.5 or y1 > H + 0.5:
        raise StudioError(f"A box lies outside the picture, which is {W} by {H} pixels.", 400)
    if x1 - x0 < 1 or y1 - y0 < 1:
        raise StudioError("A box needs a width and a height of at least one pixel.", 400)
    return [round(max(0.0, x0), 1), round(max(0.0, y0), 1), round(min(float(W), x1), 1), round(min(float(H), y1), 1)]


def _rules_in(body: dict) -> list[dict]:
    rows, book, out = body.get("rules", []), _rules_by_id(), []
    if not isinstance(rows, list):
        raise StudioError("Give the rules as a list: [{\"id\": \"TYPE-1\", \"weight\": \"clear\"}].", 400)
    for r in rows:
        rid = r.get("id") if isinstance(r, dict) else None
        if not isinstance(rid, str) or rid not in book:
            raise StudioError(f"There is no rule '{rid}'. Search the rules with GET /api/rules.", 400)
        w = r.get("weight", "clear")
        if w not in WEIGHTS:
            raise StudioError("The weight of a rule is light, clear, heavy or disqualifying.", 400)
        if all(x["id"] != rid for x in out):
            out.append({"id": rid, "weight": w})
    return out


def price(aid: str, body: dict) -> dict:
    a = _reading(aid)
    rules = _rules_in(body)
    pts = _price(float(a["score"]), rules, _rule_weights())
    return {"rules": [{**r, "points": p} for r, p in zip(rules, pts)], "points": round(sum(pts), 1)}


def add_fault(aid: str, pid: str, body: dict) -> dict:
    a = _reading(aid)
    boxes = body.get("boxes")
    if not isinstance(boxes, list) or not boxes or len(boxes) > MAX_BOXES:
        raise StudioError(f"Mark one box or up to {MAX_BOXES} boxes on the picture.", 400)
    boxes = [_box(b, a["size"]) for b in boxes]
    words = body.get("words", "")
    if not isinstance(words, str) or len(words.strip()) > MAX_WORDS:
        raise StudioError(f"Say what is wrong in {MAX_WORDS} characters or fewer.", 400)
    rules = _rules_in(body)
    with _lock:
        d = _load(pid, aid)
        if len(d["faults"]) >= MAX_FAULTS:
            raise StudioError("This reading holds as many faults as it can. Remove one first.", 400)
        fid = f"f{d['next']}"
        d["next"] += 1
        d["faults"].append({"id": fid, "day": time.strftime("%Y-%m-%d"), "at": time.strftime("%Y-%m-%d %H:%M:%S"), "boxes": boxes, "parts": _parts(a, boxes), "words": words.strip(), "rules": rules})
        _save(pid, aid, d)
    out = answer(aid, pid)
    return next(f for f in out["faults"] if f["id"] == fid) | {"person": out["person"], "tool": out["tool"]}


def remove_fault(aid: str, pid: str, fid: str) -> dict:
    _reading(aid)
    with _lock:
        d = _load(pid, aid)
        if all(f["id"] != fid for f in d["faults"]):
            raise StudioError(f"There is no fault '{fid}' on this reading.", 404)
        d["faults"] = [f for f in d["faults"] if f["id"] != fid]
        _save(pid, aid, d)
    return {"removed": fid, **{k: v for k, v in answer(aid, pid).items() if k in ("tool", "person")}}


def set_verdict(aid: str, pid: str, change: str, body: dict) -> dict:
    a = _reading(aid)
    if str(change) not in _changes(a):
        raise StudioError(f"There is no change '{change}' in this reading.", 404)
    v = body.get("verdict")
    if v is not None and v not in VERDICTS:
        raise StudioError("The verdict is right, wrong or null to clear it.", 400)
    with _lock:
        d = _load(pid, aid)
        if v is None:
            d["verdicts"].pop(str(change), None)
        else:
            d["verdicts"][str(change)] = v
        _save(pid, aid, d)
    out = answer(aid, pid)
    return {"change": str(change), "verdict": v, "tool": out["tool"], "person": out["person"]}


def set_score(aid: str, pid: str, body: dict) -> dict:
    """The typed score and the words on it, from one route: a field that is not sent is left as it was."""
    _reading(aid)
    if "score" not in body and "why" not in body:
        raise StudioError(SCORE_SAID, 400)
    s, why = body.get("score"), body.get("why")
    if "score" in body and s is not None and (isinstance(s, bool) or not isinstance(s, (int, float)) or not 0 <= s <= 100):
        raise StudioError(SCORE_SAID, 400)
    if "why" in body and why is not None and (not isinstance(why, str) or len(why.strip()) > MAX_WHY):
        raise StudioError(WHY_SAID, 400)
    with _lock:
        d = _load(pid, aid)
        if "score" in body:
            d["typed"] = s
        if "why" in body:
            d["why"] = (why or "").strip() or None
        _save(pid, aid, d)
    return {"typed": d["typed"], "why": d["why"]}


def model_json(prompt: str, image) -> dict | None:
    """ONE call to the tool's own model, the one that writes the readings (the same client, the writer setting or the newest Flash-class model),
    temperature 0, an answer in JSON. The key is the one of this call (engine.paths.PERSON_KEY, set by propose). Raises when the model gives no answer."""
    from engine import vision
    from . import settings
    model = settings.get().get("writer") or vision.newest_flash()
    if not model:
        raise RuntimeError("no writing model is known for this key")
    answer, _dollars, error = vision.write_json(model, prompt, image, temperature=0)
    if error:
        raise RuntimeError(error)
    return answer


NO_KEY = "Add a model key to get proposed rules."
MAX_PROPOSED, MAX_WHY_WORDS, MAX_PROMPT = 5, 20, 60000
log = logging.getLogger("server.corrections")


def _sheet(aid: str, boxes: list):
    """One picture for the model: the marked part cut out with a margin (left), the whole picture small with the boxes outlined (right)."""
    from PIL import Image, ImageDraw
    p = store.picture_path(aid)
    if p is None:
        raise StudioError("The picture of this reading is gone, so no rules can be proposed.", 404)
    im = Image.open(p).convert("RGB")
    W, H = im.size
    x0, y0, x1, y1 = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
    mx, my = max(24.0, (x1 - x0) * .15), max(24.0, (y1 - y0) * .15)
    crop = im.crop((int(max(0, x0 - mx)), int(max(0, y0 - my)), int(min(W, x1 + mx)), int(min(H, y1 + my))))
    if crop.width > 900:
        crop = crop.resize((900, max(1, round(crop.height * 900 / crop.width))))
    whole = im.copy()
    d = ImageDraw.Draw(whole)
    for b in boxes:
        d.rectangle(b, outline=(255, 0, 0), width=max(2, W // 200))
    whole.thumbnail((360, 360))
    sheet = Image.new("RGB", (crop.width + whole.width + 12, max(crop.height, whole.height)), (255, 255, 255))
    sheet.paste(crop, (0, 0))
    sheet.paste(whole, (crop.width + 12, 0))
    return sheet


def _line(r: dict) -> tuple[str, int]:
    test = " ".join(str(r.get("test") or r.get("sentence") or "").split())
    test = (test[:117] + "...") if len(test) > 120 else test
    return f"{r['id']} | {r.get('title', '')} | {test}", int(r.get("weight") or 2)


def _prompt(words: str, cards: list[dict]) -> tuple[str, int]:
    """The rules as id, title and one-line test. A list too long for one call keeps the heavier rules; the count left out is returned."""
    rows = sorted((_line(c) for c in cards), key=lambda t: -t[1])
    kept, size = [], 0
    for text, _w in rows:
        if size + len(text) + 1 > MAX_PROMPT:
            break
        kept.append(text)
        size += len(text) + 1
    kept_ids = {t.split(" | ")[0] for t in kept}
    ordered = [t for t, _w in (_line(c) for c in cards) if t.split(" | ")[0] in kept_ids]
    head = ("You help a designer say which design rules a marked part of a screen breaks. The picture shows, on the left, the marked part cut out with a margin and, on the right, "
            "the whole screen small with the marked boxes outlined in red. The designer wrote: " + (repr(words.strip()) if words.strip() else "(nothing)") + "\n"
            f"Pick at most {MAX_PROPOSED} rules from the list below that the marked part most likely breaks, the most likely first. Use only ids from the list. "
            f"For each, one plain sentence of at most {MAX_WHY_WORDS} words that says what in the marked part breaks it. Never quote the rule. "
            'Answer in JSON only: {"rules": [{"id": "...", "why": "..."}]}\n\nRules, one per line as id | title | test:\n')
    return head + "\n".join(ordered), len(cards) - len(kept)


def _clean(answer, book: dict) -> list[dict] | None:
    """The proposed rules of the model's answer: only ids of the studio's rule set, each once, in the model's order. None when the answer has the wrong shape."""
    rows = answer.get("rules") if isinstance(answer, dict) else None
    if not isinstance(rows, list):
        return None
    out, seen = [], set()
    for r in rows:
        rid = r.get("id") if isinstance(r, dict) else r if isinstance(r, str) else None
        if not isinstance(rid, str) or rid not in book or rid in seen:
            continue
        seen.add(rid)
        why = " ".join(str(r.get("why") or "").split()[:MAX_WHY_WORDS]) if isinstance(r, dict) else ""
        out.append({"id": rid, "why": why})
        if len(out) == MAX_PROPOSED:
            break
    return out


def propose(aid: str, pid: str, body: dict, headers=None, scope=None) -> dict:
    """The rules a marked part may break, from ONE call to the tool's model with the key of this call (header, the key the person saved, else the studio's).
    No key: an empty list and a note, no call. A model that fails or answers badly: an empty list and one line in the log. Nothing is stored."""
    a = _reading(aid)
    boxes = body.get("boxes")
    if not isinstance(boxes, list) or not boxes or len(boxes) > MAX_BOXES:
        raise StudioError(f"Mark one box or up to {MAX_BOXES} boxes on the picture.", 400)
    boxes = [_box(b, a["size"]) for b in boxes]
    words = body.get("words", "")
    words = words.strip()[:MAX_WORDS] if isinstance(words, str) else ""
    own = keys.resolve(headers or {})
    if not own and not config.gemini_key_present():
        return {"rules": [], "note": NO_KEY} if ports.status()["engine"] == "real" else {"rules": []}  # the demo engine has no model to ask: the old plain answer
    if public.enabled():  # a visitor's call counts in the limit per minute of the address, never as one of the free readings (own_key=True keeps it out of those)
        try:
            public.admit_reading(pid, public.caller_address(scope or {}, headers or {}), True)
        except public.Refused as r:
            raise StudioError(r.message, r.status) from None
    cards = service.rules_list()
    book = {c["id"]: c for c in cards}
    prompt, left_out = _prompt(words, cards)
    var = ctx.person_key_var()
    tok = var.set(own) if own else None
    try:
        answer = model_json(prompt, _sheet(aid, boxes))
    except StudioError:
        raise
    except Exception as e:
        log.info("propose: the model gave no proposal for %s (%s)", aid, redact(f"{type(e).__name__}: {e}")[:200])
        return {"rules": []}
    finally:
        if tok is not None:
            var.reset(tok)
    rules = _clean(answer, book)
    if rules is None:
        log.info("propose: the model's answer for %s had no list of rules", aid)
        return {"rules": []}
    out = {"rules": rules}
    if left_out:
        out["note"] = f"{left_out} rules were left out of the proposal."
    return out


def export() -> dict:
    """One line per reading and person who corrected anything: for the review of the engine. No picture, no box, no cookie."""
    from . import __version__
    out = []
    for f in sorted((taste.root() / "people").glob("*/corrections/*.json")):
        pid, aid = f.parent.parent.name, f.stem
        try:
            a, d = service.get_assessment(aid), _load(pid, aid)
            if not (d["faults"] or d["verdicts"] or d["typed"] is not None or d["why"]):
                continue
            ans = answer(aid, pid)
        except (StudioError, OSError, ValueError, AssertionError):
            continue
        out.append({"reading": aid, "person": pid, "day": d["updated"] or time.strftime("%Y-%m-%d", time.localtime(f.stat().st_mtime)), "version": __version__,
                    "engine": "demo" if a.get("demo") else "live", "tool": ans["tool"], "person_score": ans["person"], "typed": ans["typed"], "why": ans["why"],
                    "faults": [{"day": x["day"], "words": x["words"], "parts": x["parts"], "points": x["points"],
                                "rules": [{"id": r["id"], "weight": r["weight"], "points": r["points"]} for r in x["rules"]]} for x in ans["faults"]],
                    "verdicts": ans["verdicts"]})
    return {"feedback": out}
