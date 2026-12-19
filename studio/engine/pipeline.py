"""One screenshot in, one Assessment out (studio/DECIDE.md). Each step has its own module.

  1 boxes      two YOLO finders, joined                                      framefinder.py
  2 names      the decision model names the screen, each box and its atoms   perceive.py, names.py, atoms.py
  3 tagging    code: every element gets its own name, its box and its measures   tagging.py
  4 verdicts   the decision model decides every rule in one request, then which elements break it   decide.py
  5 changes    code: one change for each cause, with its target value   consolidate.py
No verdict comes from code and no writing model runs."""
import os
import time
import uuid
from datetime import datetime

from concurrent.futures import ThreadPoolExecutor

from . import buttons, consolidate, data, decide, framing, groups, presence, screen, tagging, zones
from .perceive import Perceived, perceive
from .boxes import to_share
from .layout import line_svg
from .framefinder import find_frames, model_label
from .score import score as compute_score, score_without_ceiling, ceiling as score_ceiling
from . import tag as tag_module
from .perceive import PerceiveError
from . import words, tall

PICTURE_SIDE = 2000          # the longest side of the working picture
QUESTION_SIDE = 1500         # the longest side of the picture sent with the questions about the whole screen
MARKS = ("bar", "clear", "order", "calm", "craft")
VERDICTS = ("broken", "partly", "kept", "not_visible", "unsure")


class AssessError(RuntimeError):
    """Decision 2 did not answer, or a part is missing. The text says what to do."""


def shrink(image, side):
    scale = min(1.0, side / max(image.size))
    return image.resize((int(image.size[0] * scale), int(image.size[1] * scale))) if scale < 1 else image


def noun_of(part):
    return part["type"]["name"] if part.get("type") else data.atlas()["comp"][part["k"]]["n"]


def frames(image, emit=lambda event: None, finder=None):
    """The frame finder alone: [{"kind", "box" (shares), "p"}], each frame snapped to its exact pixel edge."""
    find = finder or find_frames
    if tall.is_tall(image.size):                       # a whole page: full size, read in slices (tall.py)
        picture, _ = tall.working(image)
        found = tall.frames_sliced(find, picture)
    else:
        picture = shrink(image.convert("RGB"), PICTURE_SIDE)
        found = find(picture)
    width, height = picture.size
    out = []
    for part in framing.make_parts(found, framing.edges_of(picture), width, height):
        box = to_share(part["b"], width, height)
        out.append({"kind": part["k"], "box": box, "p": round(part["p"], 3)})
        emit({"part": {"id": part["id"], "k": part["k"], "box": box, "p": round(part["p"], 3), "set": None}})
    return out


def assess(image, emit=lambda event: None, *, system="lean", writer=None, finder=None, after=None, page_width=None, arm=None):
    """image: PIL.Image. Returns the Assessment (see studio/CONTRACT.md).
    page_width: the width of the page in CSS px when the sender knows it; else it is estimated from the text sizes.
    writer: accepted and ignored (no writing model runs).
    after: {"id", "score"} of the assessment this one follows; the result then carries it as "after".
    finder: a function image -> [{"kind", "box" in pixels, "p"}] that replaces the YOLO finders (tests)."""
    started = time.time()
    try:
        seen = perceive(image, emit, system, finder)
    except PerceiveError as error:
        raise AssessError(str(error)) from None
    picture, width, height = seen.picture, seen.picture.size[0], seen.picture.size[1]
    parts, decider = seen.parts, seen.decider
    times = dict(seen.extra.get("times", {}))
    mark = time.time()
    tagged = tagging.tag(picture, parts, seen.words, seen.pieces, seen.layout, page_width)
    times["tagging"] = round(time.time() - mark, 2)
    tagged.marks = seen.marks
    tagged.present = presence.present(seen.extra.get("presence", {}), parts, seen.words)             # what stands on the screen
    drawn = tag_module.draw_names(picture, tagged)
    emit({"stage": "rules"})
    mark = time.time()
    raw = seen.extra.get("groups_raw")
    grouped = (groups.from_rows(raw, tagged) if raw is not None else None) or groups.groups(tagged)
    buttons_job = ThreadPoolExecutor(1).submit(buttons.ask, decider, picture, tagged)           # button, label or switch for the disputed parts
    names_job = ThreadPoolExecutor(1).submit(groups.names, decider, picture, tagged, grouped)      # the names of groups and kinds, while request 1 runs
    last, sent = {}, set()

    def early(decision):
        """Request 1 is answered: the verdicts, the strengths and the first changes go out now; request 2 only adds places."""
        emit({"rules": sum(1 for v in decision.verdicts.values() if v["v"] != "not_visible")})
        say_verdicts(emit, last, {r: (v["v"], v["p"]) for r, v in decision.verdicts.items()})
        draft = decide.Decision(verdicts={r: dict(v) for r, v in decision.verdicts.items()}, places={})
        draft_changes, draft_strengths, _ = consolidate.build(picture.size, tagged, draft, tagged.part_of, marks=seen.marks)
        for x in draft_strengths:
            emit({"strength": {"rule": x["rule"], "title": x["title"], "where": x["where"]}})
            sent.add(x["rule"])
        for imp in draft_changes:
            emit({"finding": {**imp, "id": None, "points": None}})

    zones_job = zones.start(decider, picture)                      # the cluttered-band question, beside the others; no call while ceiling.detector is off
    decision = decide.decide(decider, picture, tagged, drawn, on_verdicts=early, arm=arm)
    times["decide"] = round(time.time() - mark, 2)
    times.update(decision.times)
    times["gemini"] = decider.table()
    detection = zones.finish(zones_job, decision.verdicts)
    if detection:
        times["zones"] = detection["seconds"]
    try:
        tagged.button_answers = buttons_job.result()
    except Exception:                                      # no answer: the check on the part's own measures stands
        tagged.button_answers = {}
    try:
        grouped = names_job.result()
    except Exception:                                     # a failed naming leaves the names of today's parts
        pass
    emit({"groups": groups.as_shares(grouped, tagged)})
    improvements, strengths, good = consolidate.build(picture.size, tagged, decision, tagged.part_of, grouped, marks=seen.marks)
    for x in strengths:
        if x["rule"] not in sent:
            emit({"strength": {"rule": x["rule"], "title": x["title"], "where": x["where"]}})
    for imp in improvements:
        emit({"finding": {**imp, "final": True}})
    say_verdicts(emit, last, {r: (v["v"], v["p"]) for r, v in decision.verdicts.items()}, decision.verdicts)
    return assemble(picture, parts, improvements, good, decision.verdicts, seen.layout, seen.marks, decider.dollars + (detection["cost"] if detection else 0.0),
                    time.time() - started, system, None, finder, after, tagged, times, groups.as_shares(grouped, tagged), getattr(decision, "possible", []), detection)


def say_verdicts(emit, last, now, verdicts=None):
    """One `judged` event for each rule whose verdict (or place) is new. `last` remembers what was sent."""
    for rule_id, (verdict, _p) in now.items():
        where = (verdicts or {}).get(rule_id, {}).get("where", [])
        if last.get(rule_id) != (verdict, len(where)):
            last[rule_id] = (verdict, len(where))
            emit({"judged": {"rule": rule_id, "v": verdict, "where": where}})


def frame_svg(part):
    """The drawing of the layout of a frame: the line of its variant, or of its system type."""
    line = part["type"].get("line", "") if part.get("type") else data.atlas()["vars"].get(part["layout"], {}).get("l", "")
    return line_svg(line, part["k"]) if line else ""


def frame_object(part, width, height):
    return {"id": part["id"], "kind": part["k"], "name": part["name"], "level": part["level"],
            "box": to_share(part["b"], width, height), "p": part["p"], "found": part["found"],
            "layout": part["layout"], "layout_name": part.get("layout_name", ""), "svg": frame_svg(part), "set": part["set"], "parent": part["parent"],
            "atoms": [{"kind": a["a"], "text": a["t"], "box": to_share(a["b"], width, height), "p": a["p"]} for a in part["atoms"]],
            "improvements": []}


def assemble(picture, parts, improvements, good, verdicts, layout, marks, cost, seconds, system, writer, finder, after=None, tagged=None, times=None, grouped_out=None, possible=None, detection=None):
    width, height = picture.size
    weights = {r: v["weight"] for r, v in data.rules().items()}
    frame_list = [frame_object(p, width, height) for p in parts]
    by_id = {f["id"]: f for f in frame_list}
    for item in improvements:
        for frame_id in item["frames"]:
            if frame_id in by_id:
                by_id[frame_id]["improvements"].append(item["id"])
    now = datetime.now()
    tally = {v: sum(1 for x in verdicts.values() if x["v"] == v) for v in VERDICTS}
    device = layout["device"][0]
    result = {
        "id": "%s-%s" % (now.strftime("%m%d-%H%M%S"), uuid.uuid4().hex[:4]), "at": now.strftime("%Y-%m-%d %H:%M"),
        "size": [width, height], "seconds": round(seconds, 1), "cost": round(cost, 4), "system": system,
        "models": {"frames": "custom" if finder else model_label(), "names": "gemini-decision-2", "writer": writer},
        "screen": screen.as_choice(layout["screen"][0] if layout["screen"] else None),
        "frame": screen.as_choice(layout["frame"][0] if layout["frame"] else None),
        "arrangement": screen.as_choice(layout["arrangement"][0] if layout["arrangement"] else None),
        "device": device, "score": compute_score(verdicts, weights), "score_without_ceiling": score_without_ceiling(verdicts, weights),
        "ceiling": {"value": round(cap[0], 2), "rule": cap[1]} if (cap := score_ceiling(verdicts)) else None,
        "marks": {k: marks[k] for k in MARKS if k in marks}, "tally": tally,
        "frames": frame_list, "groups": grouped_out or [], "improvements": improvements, "possible": possible or [], "good": good,
        "verdicts": {r: {"v": v["v"], "p": round(v["p"], 3), "seen": v.get("seen", ""), "where": v.get("where", []),
                         "improvement": v.get("improvement"), "yes": v.get("yes", {}), "cut": v.get("cut", {}), "real": v.get("real", {}), "places": v.get("places", {}),
                         **({"loss": round(v["loss"], 3)} if "loss" in v else {}),
                         **({k: v[k] for k in ("disqualifying", "figure", "limit", "unit", "measure", "at", "box", "say", "do", "zone") if k in v} if (v.get("disqualifying") or v.get("zone")) else {})} for r, v in sorted(verdicts.items())},
        "timings": dict(times or {}, words_reader=words.reader_name()),
        "unit": {"value": tagged.unit, "sure": tagged.unit_info[1], "how": tagged.unit_info[2]} if tagged is not None else None,
    }
    if detection:                                          # the cluttered-band question was asked (ceiling.detector on): what it found, kind B recorded and counting for nothing
        result["zones"] = {"flag": detection["flag"], "text": detection.get("text"), "text_check": detection.get("text_check"), "answers": detection["answers"], "kind_b": detection["kind_b"], "seconds": detection["seconds"], "cost": detection["cost"]}
        if detection["notes"]:
            result["notes"] = detection["notes"]
    if getattr(picture, "picture_cut", None):                       # a tall picture cut at 7,200 px (engine/tall.py): {"from", "to"}
        result["picture_cut"] = picture.picture_cut
    if after:
        result["after"] = {"id": after["id"], "score": after["score"]}
    return result
