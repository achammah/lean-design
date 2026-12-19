"""The list of improvements: every rule that is broken or partly kept names one, and every improvement names its rules.

Order of making
  1. Counted faults (plain code that counted words, sizes, colours) come first, because they name the words and
     the figures of the screen. One counted fault, one improvement.
  2. Rules that only Decision 2 judged broken or partly kept: Decision 2 is asked which numbered frame shows the
     fault (one call for all rules). Title, change and gain come from the rule's own text, with the name of the frame.
     Rules of one group on one frame are one improvement with several rules.
  3. A judged rule of the same group, on a frame that holds the place of a counted fault, joins that improvement.
  4. Rank: counted faults by weight, then the judged ones by weight times probability. The first three are
     level "first", the next five "then", the rest "detail"."""
from PIL import ImageDraw, ImageFont

from . import data, score as scoring
from .judge import COUNTED_P
from .boxes import area, inside, intersection, to_share

WHOLE = "whole"
FIRST, THEN = 3, 8
COLOURS = ("#e11d48", "#2563eb", "#059669", "#d97706", "#7c3aed", "#0891b2")


def group_of(rule_id):
    return rule_id.split("-")[0]


def quoted_words(part, limit=3):
    texts = []
    for atom in part["atoms"]:
        text = atom["t"].strip()
        if len(text) > 1 and text not in texts:
            texts.append(text if len(text) <= 28 else text[:27].rstrip() + "…")
    return texts[:limit]


def frame_label(part, lower=False):
    """'Top bar' or 'Top bar (“Invoices”, “Reports”)'; with lower=True the name starts small, the words stay."""
    name = part["name"].lower() if lower else part["name"]
    words = quoted_words(part)
    return "%s (%s)" % (name, ", ".join("“%s”" % w for w in words)) if words else name


def draw_numbers(image, parts, side=1500):
    """The picture with each frame boxed and numbered, for the question 'which frame shows it'."""
    scale = min(1, side / max(image.size))
    canvas = image.convert("RGB").resize((int(image.size[0] * scale), int(image.size[1] * scale)))
    pen = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=max(12, canvas.size[0] // 70))
    for part in parts:
        colour = COLOURS[part["id"] % len(COLOURS)]
        b = [v * scale for v in part["b"]]
        pen.rectangle(b, outline=colour, width=2)
        label = str(part["id"])
        tag = pen.textbbox((b[0] + 2, b[1] + 2), label, font=font)
        pen.rectangle([tag[0] - 2, tag[1] - 1, tag[2] + 2, tag[3] + 1], fill=colour)
        pen.text((b[0] + 2, b[1] + 2), label, fill="white", font=font)
    return canvas


def place_questions(rule_ids, parts):
    options = {"f%d" % p["id"]: "Frame %d, the %s" % (p["id"], p["name"].lower()) for p in parts}
    options[WHOLE] = "No single frame: the fault is spread over the whole screen."
    questions = {}
    for rule_id in rule_ids:
        rule = data.rules()[rule_id]
        questions["place__" + rule_id] = {
            "type": "choice", "criteria": options,
            "instructions": "The picture shows a screen with numbered frames. The rule: %s. %s "
                            "Which frame shows most clearly where the screen breaks this rule?"
                            % (rule["title"].rstrip("."), data.cut(rule["rule"], 300))}
    return questions


def find_places(decider, image, rule_ids, parts):
    """{rule id: frame id or None (the whole screen)}"""
    if not rule_ids:
        return {}
    if not parts:
        return {r: None for r in rule_ids}
    answers = decider.ask(draw_numbers(image, parts), place_questions(rule_ids, parts))
    places = {}
    for rule_id in rule_ids:
        answer = answers.get("place__" + rule_id)
        choice = answer["choice"] if answer else WHOLE
        places[rule_id] = None if choice == WHOLE else int(choice[1:])
    return places


def holding_frames(boxes, parts):
    """Ids of the frames a place belongs to: the smallest frame that holds the centre of each box;
    when no frame holds it (the box is a set of frames), the frames that lie inside the box."""
    ids = []
    for b in boxes:
        centre = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
        holders = [p for p in parts if p["b"][0] <= centre[0] <= p["b"][2] and p["b"][1] <= centre[1] <= p["b"][3]]
        found = [min(holders, key=lambda p: area(p["b"]))] if holders else \
            sorted((p for p in parts if inside(p["b"], b, 0.9)), key=lambda p: -area(p["b"]))
        for part in found:
            if part["id"] not in ids:
                ids.append(part["id"])
    return ids[:6]


TITLE_LIMIT = 60


def clean_text(text, limit=None):
    """No long dashes (house style); a title is cut at a word."""
    text = " ".join((text or "").replace("—", ",").replace(" – ", ", ").replace("–", "-").split())
    if limit and len(text) > limit:
        text = text[:limit - 1].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return text


def fallback_texts(frame, group):
    """Sentences from the frame name and its words, for a judged fault when no writing model is used.
    They say where to look and name the visible words; they hold no rule text."""
    label = frame_label(frame, lower=True) if frame else "the screen"
    words = quoted_words(frame, 2) if frame else []
    topic = group.lower()
    return {
        "title": "%s: %s falls short" % (frame["name"] if frame else "Whole screen", topic),
        "seen": "The %s is judged to fall short on %s." % (label if frame else "screen", topic),
        "change": "Review the %s for %s%s." % ("%s" % (frame["name"].lower() if frame else "screen"), topic,
                                                ", starting with %s" % " and ".join("“%s”" % w for w in words) if words else ""),
    }


def plan(image, parts, counted, verdicts, places):
    """The improvements before text and rank: [{"from", "title", "seen", "change", "rules", "boxes", "p", "sort", ...}].
    places: {rule id: frame id or None} for the rules that only the model judged."""
    width, height = image.size
    weights = {r: v["weight"] for r, v in data.rules().items()}
    by_id = {p["id"]: p for p in parts}
    items = []

    for finding in sorted((f for f in counted if f["kind"] == "fault" and f["rule"] in data.rules()), key=lambda f: -f["weight"]):
        boxes = [[float(v) for v in b] for b in finding["where"]][:12]
        twin = next((i for i in items if finding["rule"] in i["rules"]), None)
        if twin:                      # the same rule counted twice: one improvement, more places
            twin["boxes"] = (twin["boxes"] + boxes)[:12]
            continue
        items.append({"from": "measured", "title": finding["title"], "seen": finding["seen"], "change": finding["change"],
                      "rules": [finding["rule"]], "boxes": boxes, "p": COUNTED_P, "sort": (0, -finding["weight"])})
    counted_rules = {r for item in items for r in item["rules"]}

    open_rules = [r for r, v in verdicts.items() if v["v"] in ("broken", "partly") and r not in counted_rules]
    judged = {}
    for rule_id in open_rules:
        frame = by_id.get(places.get(rule_id))
        judged.setdefault((frame["id"] if frame else None, group_of(rule_id)), []).append(rule_id)

    for (frame_id, group), rule_ids in list(judged.items()):    # a judged rule joins a counted fault of its group in its frame
        frame = by_id.get(frame_id)
        for item in items:
            if item["from"] == "measured" and group_of(item["rules"][0]) == group and frame and \
                    any(intersection(b, frame["b"]) > 0.5 * area(b) for b in item["boxes"]):
                item["rules"] += rule_ids
                del judged[(frame_id, group)]
                break

    priority = lambda r: weights[r] * verdicts[r]["p"]
    for (frame_id, group), rule_ids in judged.items():
        frame = by_id.get(frame_id)
        rule_ids = sorted(rule_ids, key=priority, reverse=True)
        boxes = [frame["b"]] if frame else [[0, 0, width, height]]
        items.append({"from": "judged", **fallback_texts(frame, data.rules()[rule_ids[0]]["group"]), "rules": rule_ids,
                      "boxes": boxes, "whole": frame is None, "frame": frame_id, "needs_text": True,
                      "p": round(max(verdicts[r]["p"] for r in rule_ids), 3), "sort": (1, -sum(priority(r) for r in rule_ids))})
    return items


def add_confirmed(items, confirmed, parts, size):
    """Appends the faults that the writing model found and Decision 2 confirmed. Each has its own text."""
    by_id = {p["id"]: p for p in parts}
    for c in confirmed:
        frame = by_id.get(c["frame"])
        items.append({"from": "written", "title": c["title"], "seen": c["seen"], "change": c["change"], "gain": c.get("gain", ""),
                      "rules": [c["rule"]], "whole": frame is None,
                      "boxes": [by_id[f]["b"] for f in c.get("frames") or [c["frame"]] if f in by_id] or [[0, 0, size[0], size[1]]],
                      "frame": c["frame"], "p": c["p"], "sort": (1, -c["p"])})


def finish(image, parts, items, counted, verdicts, strengths=()):
    """Points, rank, level, links. Returns (improvements, good). Each broken or partly rule gets 'improvement'."""
    width, height = image.size
    weights = {r: v["weight"] for r, v in data.rules().items()}
    score_view = verdicts_for_score(verdicts)
    raw = [scoring.points(score_view, weights, item["rules"]) for item in items]
    for item, value in zip(items, scoring.round_points(raw)):
        item["points"] = value
    items.sort(key=lambda item: (item["sort"][0], -item["points"]))
    improvements = []
    for rank, item in enumerate(items, 1):
        where = [to_share(b, width, height) for b in item["boxes"]]
        gain = item.get("gain") or "The score rises by %.1f points when this is fixed." % item["points"]
        improvements.append({
            "id": rank, "rank": rank, "level": "first" if rank <= FIRST else "then" if rank <= THEN else "detail",
            "title": clean_text(item["title"], TITLE_LIMIT), "seen": clean_text(item["seen"]), "change": clean_text(item["change"]),
            "gain": clean_text(gain), "points": item["points"], "rules": item["rules"], "where": where,
            "frames": [] if item.get("whole") else holding_frames(item["boxes"], parts), "from": item["from"], "p": item["p"]})
        for rule_id in item["rules"]:
            if rule_id in verdicts:
                verdicts[rule_id]["improvement"] = rank
                verdicts[rule_id]["where"] = where
                verdicts[rule_id]["seen"] = improvements[-1]["seen"]
    return improvements, good_points(strengths, verdicts)


def verdicts_for_score(verdicts):
    return {r: {"v": v["v"], "p": v["p"]} for r, v in verdicts.items()}


def good_points(strengths, verdicts):
    """The 3 to 5 strengths that stand out: the heaviest rules that are kept with the highest probability."""
    ranked = sorted((x for x in strengths if verdicts.get(x["rule"], {}).get("v") == "kept"),
                    key=lambda x: -data.rules()[x["rule"]]["weight"] * verdicts[x["rule"]]["p"])
    return [{"title": x["title"], "seen": x["seen"], "rules": [x["rule"]], "where": x["where"]} for x in ranked[:5]]


def counted_strengths(counted, width, height):
    """Counted good points of the plain code as strengths: {"rule", "title", "seen", "where" (shares)}."""
    out, taken = [], set()
    for f in counted:
        if f["kind"] == "good" and f["rule"] in data.rules() and f["rule"] not in taken:
            taken.add(f["rule"])
            out.append({"rule": f["rule"], "title": f["title"], "seen": f["seen"], "where": [to_share(b, width, height) for b in f["where"]][:12]})
    return out
