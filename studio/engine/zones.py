"""The cluttered band of controls (kind A) as a disqualifying fault. Off unless calibration.json `ceiling.detector` is true.

The tool's own text model is asked the question of `data/zones_prompt.txt` twice, side by side,
with two seeds. The screen is FLAGGED only when both answers hold a kind A zone and one box of each overlap with an IoU of 0.5 or more.
Kind B is recorded and counts for nothing. A failed or malformed answer is no flag and a line in `notes`; the reading never fails because of this question.
A flagged screen gets one verdict of RULE (broken, measured, `disqualifying`, figure = rows of controls counted, limit LIMIT) and the ceiling of engine/score.py then applies."""
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

from . import score as scoring, vision

TEXT_RULE = "DENS-2"       # "Chunk everything; walls of anything fail": a mass of text with no structure is exactly a wall; weight 3, the heaviest of the rule set
RULE = "DENS-5"            # "Visibility without the kitchen sink": the rule of the set whose subject is too many controls shown at once
LIMIT = 3                  # rows of controls the band may hold
UNIT = "rows of controls"
MEASURE = "Rows of controls between the top bar and the content"
SEEDS = (101, 202)
TEMPERATURE = 0.1
QUESTION_SIDE = 1500
IOU = 0.5
VERDICT_P = 0.95
PROMPT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "zones_prompt.txt")


def enabled():
    return bool(scoring.CEILING.get("detector"))


def prompt():
    with open(PROMPT_FILE, encoding="utf-8") as f:
        return f.read()


def parse(text):
    """The zones of one answer: [{"kind", "box": [x0, y0, x1, y1] in thousandths, "count", "what"}]. ValueError when the answer is not of the stated shape."""
    try:
        doc = json.loads(text)
        zones = doc["zones"]
        if not isinstance(zones, list):
            raise ValueError("zones is not a list")
        out = []
        for z in zones:
            box = z["box"]
            x0, y0, x1, y1 = (box[k] for k in ("x0", "y0", "x1", "y1"))
            if z["kind"] not in ("A", "B") or any(isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 1000 for v in (x0, y0, x1, y1)) or not (x0 < x1 and y0 < y1):
                raise ValueError("a zone has a wrong kind or box")
            count = z.get("count")
            out.append({"kind": z["kind"], "box": [float(x0), float(y0), float(x1), float(y1)], "count": int(count) if isinstance(count, (int, float)) and not isinstance(count, bool) else 0,
                        "what": str(z.get("what", ""))[:200]})
        return out
    except (ValueError, KeyError, TypeError, IndexError) as error:
        raise ValueError("the answer is not of the stated shape: %s" % str(error)[:80]) from None


def iou(a, b):
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    inter = w * h
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def flag_of(first, second, kind="A"):
    """The flag of two parsed answers, or None: the best pair of zones of `kind` (one of each answer) with an IoU of IOU or more."""
    best = None
    for a in (z for z in first if z["kind"] == kind):
        for b in (z for z in second if z["kind"] == kind):
            value = iou(a["box"], b["box"])
            if value >= IOU and (best is None or value > best[0]):
                best = (value, a, b)
    if best is None:
        return None
    value, a, b = best
    return {"iou": round(value, 3), "rows": (a["count"] + b["count"]) / 2.0, "box": [round((a["box"][i] + b["box"][i]) / 2000.0, 4) for i in range(4)]}


def box_of(zone_list):
    z = next(z for z in zone_list if z["kind"] == "B")
    return {"rows": float(z["count"]), "box": [round(v / 1000.0, 4) for v in z["box"]]}


def call_model(decider, model, image, seed):
    """One call: (text, dollars, error). The engine's own post with its retries."""
    body = {"contents": [{"role": "user", "parts": [{"inline_data": {"mime_type": "image/jpeg", "data": vision.jpeg_base64(image)}}, {"text": prompt()}]}],
            "generationConfig": {"temperature": TEMPERATURE, "seed": seed, "responseMimeType": "application/json", "thinkingConfig": {"thinkingLevel": vision.THINKING}}}
    reply = vision.post(vision.TEXT_URL % model, body, timeout=vision.WRITE_TIMEOUT, step="zones")
    if reply.get("error"):
        return None, 0.0, vision.hide_key(reply["error"])
    usage = reply.get("usageMetadata") or {}
    price_in, price_out = vision.TEXT_PRICE.get(model, vision.TEXT_PRICE["default"])
    dollars = usage.get("promptTokenCount", 0) * price_in + (usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0)) * price_out
    try:
        text = "".join(p.get("text", "") for p in reply["candidates"][0]["content"]["parts"] if not p.get("thought"))
    except (KeyError, IndexError, TypeError):
        return None, dollars, "the model answered no text"
    return text, dollars, None


def detect(decider, picture, model=None):
    """The question twice, side by side. Returns {"flag", "answers", "kind_b", "notes", "cost", "seconds"}; never raises."""
    started = time.time()
    out = {"flag": None, "text": None, "text_check": None, "answers": [], "kind_b": [], "notes": [], "cost": 0.0, "seconds": 0.0}
    try:
        model = model or vision.newest_flash()
        if not model:
            out["notes"].append("zones: no text model found, the question was not asked")
            return out
        image = picture.convert("RGB")
        scale = min(1.0, QUESTION_SIDE / max(image.size))
        if scale < 1:
            image = image.resize((max(1, int(image.size[0] * scale)), max(1, int(image.size[1] * scale))))
        with ThreadPoolExecutor(2) as pool:
            replies = list(pool.map(lambda seed: call_model(decider, model, image, seed), SEEDS))
        parsed = []
        for number, (text, dollars, error) in enumerate(replies, 1):
            out["cost"] += dollars
            if error is not None:
                out["notes"].append("zones: answer %d failed: %s" % (number, str(error)[:120]))
                parsed.append(None)
                continue
            try:
                zones = parse(text)
                parsed.append(zones)
                out["answers"].append(zones)
                out["kind_b"] += [z for z in zones if z["kind"] == "B"]
            except ValueError as error:
                out["notes"].append("zones: answer %d is malformed: %s" % (number, error))
                parsed.append(None)
        if all(p is not None for p in parsed):
            out["flag"] = flag_of(*parsed)
            out["text"] = flag_of(*parsed, kind="B")                 # a mass of text found twice at the same place
        if out["text"] is None:                                      # found by one answer only: a change to check, at no cost
            holders = [p for p in parsed if p is not None and any(z["kind"] == "B" for z in p)]
            if len(holders) == 1:
                out["text_check"] = box_of(holders[0])
    except Exception as error:                              # the reading never fails because of this question
        out["notes"].append("zones: the question failed: %s" % str(error)[:120])
    out["seconds"] = round(time.time() - started, 2)
    out["cost"] = round(out["cost"], 5)
    return out


TARGET = LIMIT - 1          # rows of controls that lift the ceiling: the count must come under LIMIT
DONE = "At most %d rows of controls stand above the content." % TARGET


def sentence(rows):
    n = int(rows) if float(rows).is_integer() else rows
    return ("%s rows of controls stand between the top bar and the content." % n,
            "Keep %d rows at most; move the other controls behind one button or below the content." % TARGET)


def title(rows):
    """The name of the fault itself, for the change's title (a title that names the consequence is unclear)."""
    n = int(rows) if float(rows).is_integer() else rows
    return "%s rows of controls stand above the content" % n


def text_sentence(blocks):
    n = int(blocks)
    lead = "%d blocks of text stand together with no heading or group." % n if n >= 2 else "A mass of text stands together with no heading or group."
    return lead, "Break them into groups with a heading each, or cut the text." if n >= 2 else "Break it into groups with a heading each, or cut the text."


def apply_text(verdicts, detection):
    """Kind B: both answers (`text`) give a measured, broken verdict of TEXT_RULE (not disqualifying); one answer (`text_check`) gives the same change to check, at no cost."""
    found, both = detection.get("text") or detection.get("text_check"), bool(detection.get("text"))
    if not found:
        return None
    blocks = max(1, int(round(found["rows"])))
    say, do = text_sentence(blocks)
    extra = {"zone": "both" if both else "one", "figure": float(blocks), "limit": 1.0, "unit": "blocks of text", "measure": "Blocks of text that stand together with no structure", "box": found["box"], "say": say, "do": do}
    if both:
        old = verdicts.get(TEXT_RULE) or {"yes": {}, "cut": {}, "real": {}, "facts": []}
        verdicts[TEXT_RULE] = {**old, "v": "broken", "p": max(VERDICT_P, old.get("p", 0) if old.get("v") == "broken" else 0), **extra}
    else:
        old = verdicts.get(TEXT_RULE) or {"v": "not_visible", "p": 1.0, "yes": {}, "cut": {}, "real": {}, "facts": []}
        verdicts[TEXT_RULE] = {**old, **extra}              # the verdict and its cost stay what they were
    return verdicts[TEXT_RULE]


def apply(verdicts, detection):
    """Puts the flags into `verdicts`: kind A as the verdict of RULE (a flag whose rows are under LIMIT is no fault: a note, no verdict), kind B as TEXT_RULE. Returns the verdict of RULE or None."""
    apply_text(verdicts, detection)
    flag = detection.get("flag")
    if not flag:
        return None
    rows = int(round(flag["rows"]))
    if rows < LIMIT:
        detection["notes"].append("zones: flagged with %d rows of controls, under the limit of %d: no fault" % (rows, LIMIT))
        return None
    say, do = sentence(rows)
    old = verdicts.get(RULE) or {"yes": {}, "cut": {}, "real": {}, "facts": []}
    verdicts[RULE] = {**old, "v": "broken", "p": max(VERDICT_P, old.get("p", 0) if old.get("v") == "broken" else 0), "disqualifying": True, "figure": float(rows), "limit": float(LIMIT),
                      "unit": UNIT, "measure": MEASURE, "box": flag["box"], "say": say, "do": do, "title": title(rows), "done": DONE}
    return verdicts[RULE]


def start(decider, picture):
    """The job of the question, started beside the other questions of the reading; None (no call at all) while the switch `ceiling.detector` is off."""
    if not enabled():
        return None
    return ThreadPoolExecutor(1).submit(detect, decider, picture)


def finish(job, verdicts):
    """Waits for the job and puts a flag into `verdicts`. Returns the detection (what the record keeps) or None when there was no job."""
    if job is None:
        return None
    try:
        detection = job.result()
    except Exception as error:
        detection = {"flag": None, "answers": [], "kind_b": [], "notes": ["zones: the question failed: %s" % str(error)[:120]], "cost": 0.0, "seconds": 0.0}
    apply(verdicts, detection)
    return detection
