"""The decision model decides every rule. Code only builds what it is shown and reads what it answers (studio/DECIDE.md).

Request 1 (one call): the pictures (the screen, the screen with the boxes and names drawn on it, a cut-out of each large part),
the tagged screen as text, and one question for each rule that has something to say about this screen. A question carries the
facts that code measured for its rule and the limit. Answers are probabilities of "yes"; a question fails when its yes is
under its cut-off (engine/rules/cutoffs.json, else 0.5).
Request 2 (one call): for each broken rule, which elements break it (a choice over the names of the elements it is about).

verdict of a rule:  not_visible  nothing on this screen for it, or one picture cannot show it
                    kept         every question holds                broken   every question fails
                    partly       some fail, some hold                unsure   a question is within 0.05 of its cut-off
                    p            kept: the weakest yes · broken: 1 - the strongest yes among the failed · partly: 1 - the weakest yes"""
import json
import os
import time
from dataclasses import dataclass, field

from PIL import Image

from . import data, judge
from . import scope
from .paths import ENGINE_DIR
from .rules import all_rules
from .tagged import Screen

CUTOFFS = ENGINE_DIR / "rules" / "cutoffs.json"
DEFAULT_CUT = 0.5
UNSURE_BAND = 0.05
UNTUNED_BAND = 0.2         # a question with no tuned cut-off: only a clear answer counts
MAX_CUTOUTS = 8
MAX_ELEMENT_CHOICES = 24
WHOLE = "whole_screen"
TOKEN_LIMIT = 250_000
SKIP_ATOM_KINDS = ("divider",)


@dataclass
class Decision:
    verdicts: dict                         # rule id -> {"v", "p", "yes": {ask key: yes}, "cut": {...}, "facts": [Fact], "why": str}
    places: dict = field(default_factory=dict)      # rule id -> [(element id, probability)]
    raw: dict = field(default_factory=dict)         # the answers as the model gave them
    skipped: dict = field(default_factory=dict)     # rule id -> why it was not asked
    tokens: int = 0
    times: dict = field(default_factory=dict)       # seconds of request 1 and request 2


def cutoffs():
    try:
        loaded = json.loads(CUTOFFS.read_text())
    except (OSError, ValueError):
        return {}
    return {k: (v if isinstance(v, (int, float)) else v.get("cut", v.get("cutoff", DEFAULT_CUT))) for k, v in loaded.items()
            if isinstance(v, (int, float, dict))}


def tagged_text(screen):
    """The tagged screen as text, one line for each element."""
    lines = ["Screen %g x %g CSS px, %s. Job: %s. Frame: %s. Arrangement: %s. One CSS px is %g picture px."
             % (screen.width, screen.height, screen.device, screen.kind, screen.frame, screen.arrangement, screen.unit)]
    for e in screen.elements:
        parts = ["%s | %s" % (e.id, e.kind), "box %s" % ",".join("%g" % v for v in e.box)]
        if e.layout:
            parts.append("layout %s" % e.layout)
        if e.text:
            parts.append('words "%s"' % e.text[:80])
        if e.ink:
            parts.append("size %g weight %d colour %s on %s contrast %g%s%s" % (
                e.ink.size, e.ink.weight, e.ink.colour, e.ink.ground, e.ink.contrast,
                " lines %d" % e.ink.lines if e.ink.lines > 1 else "", " align " + e.ink.align if e.ink.align else ""))
        for label, value in (("fill", e.fill), ("border", e.border), ("state", e.state), ("like", e.like)):
            if value:
                parts.append("%s %s" % (label, value))
        if e.radius:
            parts.append("radius %g" % e.radius)
        if e.shadow:
            parts.append("shadow")
        lines.append(" | ".join(parts))
    return "\n".join(lines)


def facts_text(entry, screen):
    """('Measured on this screen: ...', facts) for one rule; ('', []) when nothing can be measured."""
    fn = entry.get("facts")
    if not fn:
        return "", []
    try:
        facts = fn(screen) or []
    except Exception:       # a measure that fails is no reason to lose the rule
        return "", []
    lines = []
    for f in facts:
        line = f.says + (" (limit: %s)" % f.limit if f.limit else "")
        if f.at:
            line += " at " + ", ".join(f.at[:6])
        lines.append(line)
    return ("Measured on this screen: " + "; ".join(lines) + ".") if lines else "", facts


def about_present(entry, screen):
    about = entry.get("about") or ()
    return not about or any(e.kind in about or e.level in about for e in screen.elements)


@dataclass
class Arm:
    """How the model is asked (tune-pairs compares them): `question` "entry" (the question of engine/rules, one for each part of a
    rule) or "old" (today's question, data.rule_question, one for each rule); `facts` puts the measured facts in the question;
    `tagged` sends the tagged screen as text; `cutouts` sends a cut-out of each large part."""
    question: str = "entry"           # or "calibrated": A, B and C of every rule, one verdict from engine.calibrate, picture only
    facts: bool = True
    tagged: bool = True
    cutouts: bool = True


def not_asked(rule_id, entry, screen):
    """(verdict, why) when a still picture cannot show the rule or it does not speak about this screen; None when it is asked.
    A rule that a person adds has no entry: it is asked, except the subjects of method and speed."""
    if rule_id.split("-")[0] in ("METH", "PERF"):              # how to review and how fast: no still picture shows them, whatever an entry says
        return "not_visible", "a still picture cannot show method or speed"
    if not entry:
        return None
    if entry.get("seen") != "still":
        return "not_visible", "one picture cannot show it: %s" % entry.get("seen")
    reason = scope.skip_reason(rule_id, screen)
    if reason:
        return "not_visible", reason
    if not about_present(entry, screen):
        return "not_visible", "no such element on this screen"
    return None


def build_calibrated_questions(screen, entries=None):
    """The three question sets of tune-pairs for engine.calibrate: A (today's question on the picture), B (the same with the
    facts of the rule in its text) and C (each question of the rule's entry with the facts in its text).
    Returns (questions, index, facts): index maps a key to (rule id, "A" | "B" | ask key)."""
    entries = entries or all_rules()
    questions, index, facts = {}, {}, {}
    for rule_id in data.rules():
        entry = entries.get(rule_id)
        if not_asked(rule_id, entry, screen):
            continue
        key = data.safe_key("A__" + rule_id)
        questions[key], index[key] = data.rule_question(rule_id), (rule_id, "A")
        text, facts[rule_id] = facts_text(entry, screen)
        question = data.rule_question(rule_id)
        if text:
            question["instructions"] = question["instructions"].replace(" Which verdict fits", " " + text + " Which verdict fits", 1)
        key = data.safe_key("B__" + rule_id)
        questions[key], index[key] = question, (rule_id, "B")
        for ask in entry.get("ask", []):
            if scope.skip_reason(rule_id, screen, ask["key"]):
                continue
            key = data.safe_key("%s__%s" % (rule_id, ask["key"]))[:64]
            questions[key] = {"type": "noul", "instructions": ask["q"] + (" " + text if text else ""),
                              "criteria": {"true_description": ask["yes"], "false_description": ask["no"]}}
            index[key] = (rule_id, ask["key"])
    return questions, index, facts


def calibrated_verdicts(answers, index, facts, screen=None):
    """{rule id: verdict} from the raw answers, by engine.calibrate (one verdict and a true probability for each rule)."""
    from . import calibrate
    raw = {}
    for key, (rule_id, which) in index.items():
        answer = answers.get(key)
        if not answer:
            continue
        if which in ("A", "B"):
            p = answer["probabilities"]
            raw.setdefault(rule_id, {})[which] = p.get("follows", 0.0) / max(p.get("follows", 0.0) + p.get("breaks", 0.0), 1e-9)
        elif yes_of(answer) is not None:
            raw.setdefault(rule_id, {}).setdefault("C", {})[which] = yes_of(answer)
    verdicts, entries = {}, all_rules()
    for rule_id in data.rules():
        got = raw.get(rule_id)
        if not got:
            why = not_asked(rule_id, entries.get(rule_id), screen) if screen is not None else None
            v, reason = why or ("unsure", "no answer")
            verdicts[rule_id] = {"v": v, "p": 1.0 if v == "not_visible" else 0.0, "yes": {}, "cut": {}, "facts": facts.get(rule_id, []), "why": reason}
            continue
        c = got.get("C", {})
        result = calibrate.verdict(rule_id, {"A": got.get("A"), "B": got.get("B"), "C": list(c.values())}, facts.get(rule_id, []))
        verdicts[rule_id] = {"v": result["v"], "p": result["p"], "yes": dict(c), "cut": {k: DEFAULT_CUT for k in c},
                             "facts": facts.get(rule_id, []), "yesAB": {k: got[k] for k in ("A", "B") if k in got}}
    return verdicts


def build_questions(screen, entries=None, arm=None):
    """(questions, index, skipped, facts). index: question key -> (rule id, ask key or None for the present question)."""
    entries = all_rules() if entries is None else entries
    arm = arm or Arm()
    questions, index, skipped, facts = {}, {}, {}, {}
    for rule_id in data.rules():
        entry = entries.get(rule_id)
        if arm.question == "old":                           # today's question for every rule, whatever its entry says
            key = data.safe_key("rule__" + rule_id)
            questions[key], index[key] = data.rule_question(rule_id), (rule_id, None)
            continue
        if not entry:                                       # a rule with no entry in engine/rules is not asked
            skipped[rule_id] = "no question yet"
            continue
        reason = not_asked(rule_id, entry, screen)
        if reason:
            skipped[rule_id] = reason[1]
            continue
        text, facts[rule_id] = facts_text(entry, screen) if arm.facts else ("", [])
        for ask in entry.get("ask", []):
            key = data.safe_key("%s__%s" % (rule_id, ask["key"]))[:64]
            questions[key] = {"type": "noul", "instructions": ask["q"] + (" " + text if text else ""),
                              "criteria": {"true_description": ask["yes"], "false_description": ask["no"]}}
            index[key] = (rule_id, ask["key"])
    return questions, index, skipped, facts


def cutouts(picture, screen, limit=MAX_CUTOUTS):
    """A cut-out of each large part, big enough to read: the largest parts first, near-copies left out."""
    unit = screen.unit
    chosen = []
    for e in sorted((e for e in screen.elements if e.level != "atom"), key=lambda e: -e.w * e.h):
        box = [v * unit for v in e.box]
        if (box[2] - box[0]) < 40 or (box[3] - box[1]) < 24:
            continue
        if any(abs(b[0] - box[0]) + abs(b[1] - box[1]) + abs(b[2] - box[2]) + abs(b[3] - box[3]) < 12 for _, b in chosen):
            continue
        chosen.append((e, box))
        if len(chosen) >= limit:
            break
    out = []
    for e, box in chosen:
        margin = 0.03 * max(box[2] - box[0], box[3] - box[1]) + 4
        crop = picture.crop([int(max(0, box[0] - margin)), int(max(0, box[1] - margin)),
                             int(min(picture.size[0], box[2] + margin)), int(min(picture.size[1], box[3] + margin))])
        zoom = min(1000 / max(crop.size), max(1.0, 420 / min(crop.size)))
        if abs(zoom - 1) > 0.05:
            crop = crop.resize((max(8, int(crop.size[0] * zoom)), max(8, int(crop.size[1] * zoom))))
        out.append((e.id, crop))
    return out


def image_input(image, quality=85):
    from .vision import jpeg_base64
    return {"type": "image", "mime_type": "image/jpeg", "data": jpeg_base64(image, quality)}


TALL_SIDE = 2800        # the longest side of Picture 1 and Picture 2 for a tall picture (a whole page); cut-outs stay full size


def overview(image):
    """The picture as sent whole: as it is, or for a tall picture (engine/tall.py) with its longest side at TALL_SIDE."""
    from . import tall
    if not tall.is_tall(image.size) or max(image.size) <= TALL_SIDE:
        return image
    scale = TALL_SIDE / max(image.size)
    return image.resize((max(1, int(image.size[0] * scale)), TALL_SIDE))


def build_inputs(picture, screen, drawn, with_cutouts=True, with_tagged=True):
    inputs = [{"type": "text", "text": "The tagged screen, one line for each element (names, boxes and measures in CSS px):\n" + tagged_text(screen)}] if with_tagged else []
    inputs += [{"type": "text", "text": "Picture 1: the screen."}, image_input(overview(picture)),
              {"type": "text", "text": "Picture 2: the same screen with each part framed and named."}, image_input(overview(drawn))]
    if with_cutouts:
        for element_id, crop in cutouts(picture, screen):
            inputs += [{"type": "text", "text": "Cut-out of %s, enlarged:" % element_id}, image_input(crop)]
    return inputs


def classify_rule(yes, cut, band=UNSURE_BAND):
    """(verdict, p) of one rule from the yes of its questions and their cut-offs."""
    if not yes:
        return "unsure", 0.0
    margins = {k: yes[k] - cut[k] for k in yes}
    if min(abs(m) for m in margins.values()) < band:
        return "unsure", 0.5
    failed = [k for k, m in margins.items() if m < 0]
    if not failed:
        return "kept", round(min(yes.values()), 3)
    if len(failed) == len(yes):
        return "broken", round(1 - max(yes[k] for k in failed), 3)
    return "partly", round(1 - min(yes.values()), 3)


def request(decider, inputs, questions):
    """One request; the answers by key. Several of at most 900 questions only when the questions are more than that."""
    from .vision import DECISION_URL, MAX_QUESTIONS, post
    answers, keys = {}, list(questions)
    for start in range(0, len(keys), MAX_QUESTIONS):
        part = {k: questions[k] for k in keys[start:start + MAX_QUESTIONS]}
        reply = post(DECISION_URL, {"model": decider.model, "input": inputs, "questions": part})
        with decider._lock:
            decider.calls += 1
            decider.tokens += (reply.get("usage") or {}).get("total_input_tokens", 0)
            if reply.get("error"):
                decider.errors.append(str(reply["error"])[:300])
        answers.update(reply.get("answers") or {})
    return answers


def yes_of(answer):
    return float(answer["noul"]) if answer and "noul" in answer else None


def decide(decider, picture, screen, drawn, emit=lambda event: None, arm=None, on_verdicts=None):
    arm = arm or Arm(question=os.environ.get("STUDIO_ARM", "real"))
    if arm.question == "real":
        return decide_real(decider, picture, screen, drawn, arm, on_verdicts)
    if arm.question == "calibrated":
        return decide_calibrated(decider, picture, screen, drawn, arm, on_verdicts)
    questions, index, skipped, facts = build_questions(screen, arm=arm)
    start = time.time()
    answers = request(decider, build_inputs(picture, screen, drawn, arm.cutouts, arm.tagged), questions)
    request1 = round(time.time() - start, 2)
    cuts = cutoffs()
    by_rule, old = {}, {}
    for key, (rule_id, ask_key) in index.items():
        answer = answers.get(key)
        if ask_key is None:                                 # a rule with no entry: today's verdict question
            if answer:
                old[rule_id] = judge.classify(answer["probabilities"]) + (answer["probabilities"],)
            continue
        y = yes_of(answer)
        if y is not None:
            by_rule.setdefault(rule_id, {})[ask_key] = (key, y)
    verdicts = {}
    for rule_id, got in by_rule.items():
        yes = {k: y for k, (_, y) in got.items()}
        cut = {k: cuts.get(key, DEFAULT_CUT) for k, (key, _) in got.items()}
        tuned = all(key in cuts for key, _ in got.values())
        v, p = classify_rule(yes, cut, UNSURE_BAND if tuned else UNTUNED_BAND)
        verdicts[rule_id] = {"v": v, "p": p, "yes": yes, "cut": cut, "facts": facts.get(rule_id, [])}
    for rule_id, (v, p, probabilities) in old.items():
        verdicts[rule_id] = {"v": v, "p": round(p, 3), "yes": {"rule": probabilities.get("follows", 0.0)}, "cut": {}, "facts": []}
    for rule_id, why in skipped.items():
        unasked = why == "no question yet"
        verdicts[rule_id] = {"v": "unsure" if unasked else "not_visible", "p": 0.0 if unasked else 1.0, "yes": {}, "cut": {}, "facts": [], "why": why}
    for rule_id in data.rules():
        verdicts.setdefault(rule_id, {"v": "unsure", "p": 0.0, "yes": {}, "cut": {}, "facts": []})
    decision = Decision(verdicts=verdicts, raw=answers, skipped=skipped, tokens=decider.tokens, times={"request1": request1})
    if on_verdicts:                                  # the verdicts are known: the caller can show them before the second request
        on_verdicts(decision)
    start = time.time()
    decision.places = find_elements(decider, picture, screen, drawn, decision, arm)
    decision.times["request2"] = round(time.time() - start, 2)
    return decision


ORIGINAL = None        # the key of the one question of a rule that has no entry in engine/rules


def failed(fact):
    """A fact whose figure misses its limit. `holds` may be a numpy bool, so it is never compared with `is False`."""
    return fact.holds is not None and not bool(fact.holds)


def sensible(fact):
    """False for a figure that makes no sense to show: a target of 0 px, "0 of 0", a limit that the present value already meets.
    Such a fact is dropped from the change; the verdict stays."""
    if "0 of 0" in fact.says:
        return False
    want, now = fact.want, fact.now
    if isinstance(want, tuple) and len(want) == 2 and not any(isinstance(x, str) for x in want):
        lo, hi = want
        if lo == 0 and hi == 0 and fact.unit in ("px", "%", ""):
            return False
        if isinstance(now, (int, float)) and (lo is None or now >= lo) and (hi is None or now <= hi):
            return False
    return True


def failed_questions(v):
    """The keys of the questions of a rule whose yes is under their cut-off, the weakest first; [None] for a rule that was
    judged as a whole (a rule with no entry), [] when none failed."""
    if v.get("real"):                                  # the real-screen form: every question at `possible` or more, the surest first
        return [k for k, p in sorted(v["real"].items(), key=lambda kv: -kv[1]) if p >= real_thresholds()[1]]
    if v["v"] not in ("broken", "partly"):
        return []
    if not v["cut"]:
        return [ORIGINAL]
    failed = [k for k in v["yes"] if v["yes"][k] < v["cut"].get(k, DEFAULT_CUT)]
    return sorted(failed, key=lambda k: v["yes"][k]) or [min(v["yes"], key=v["yes"].get)]


def facts_by_question(v, keys, rule_id=None):
    """{question key: [facts]}: the failed, sensible facts of a rule, each with the question it belongs to. The question names its
    fact by the start of the fact's words (`from` in the entry's ask); a fact may name its question (`fact.ask`); else a rule
    with one failed question gives it all its facts, and a rule with several gives them one by one in the order of the questions."""
    facts = [f for f in v["facts"] if failed(f) and sensible(f)]
    asks = {a["key"]: a for a in (all_rules().get(rule_id) or {}).get("ask", [])} if rule_id else {}
    out = {k: [] for k in keys}
    for i, f in enumerate(facts):
        named = getattr(f, "ask", "")
        by_from = next((k for k in keys if asks.get(k, {}).get("from") and f.says.startswith(asks[k]["from"])), None)
        owned = any(a.get("from") and f.says.startswith(a["from"]) for a in asks.values())     # the fact belongs to another question of the rule
        if owned and by_from is None and not named:
            continue
        if named and named not in out:            # it measures another question of the rule, which did not fail (or none at all): no evidence for this one
            continue
        key = named if named in out else by_from or (keys[0] if len(keys) == 1 else keys[min(i, len(keys) - 1)])
        out[key].append(f)
    return out


ABSENT_TEXT = "The thing that this question is about is not on this screen at all."
CANNOT_TEXT = "One still picture cannot show it: it needs movement, code or another screen."
SURE_AT, POSSIBLE_AT = 0.6928, 0.45          # p of a question: a change in the list / a change in `possible`; engine/rules/cutoffs.json real.no_second overrides


def real_thresholds():
    from . import calibrate
    block = calibrate.model()["real"].get("no_second") or {}
    return block.get("sure", SURE_AT), block.get("possible", POSSIBLE_AT)


def build_real_questions(screen, entries=None):
    """The form tuned on real screens: one choice of four (kept, broken, absent, cannot show) for each question of each rule's entry,
    no facts in the text. Returns (questions, index, facts, skipped): index key -> (rule id, ask key)."""
    from . import calibrate
    entries = entries or all_rules()
    aside = set(calibrate.model()["real"].get("set_aside", []))
    questions, index, facts, skipped = {}, {}, {}, {}
    for rule_id in data.rules():
        entry = entries.get(rule_id)
        reason = not_asked(rule_id, entry, screen)
        if reason:
            skipped[rule_id] = reason[1]
            continue
        _, facts[rule_id] = facts_text(entry, screen)
        for ask in entry.get("ask", []):
            name = "%s.%s" % (rule_id, ask["key"])
            if name in aside or scope.skip_reason(rule_id, screen, ask["key"]):
                continue
            key = data.safe_key("c__%s__%s" % (rule_id, ask["key"]))[:64]
            questions[key] = {"type": "choice", "instructions": ask["q"] + " Which of these fits this screen?",
                              "criteria": {"kept": ask["yes"], "broken": ask["no"], "absent": ABSENT_TEXT, "cannot_show": CANNOT_TEXT}}
            index[key] = (rule_id, ask["key"])
    return questions, index, facts, skipped


def real_verdicts(answers, index, facts, skipped, screen):
    """{rule id: verdict}. Each question gets p (probability that a careful reader confirms it, engine.calibrate.real_p_confirmed);
    v["real"] = {ask key: p}. A rule is broken when a question reaches `sure`, unsure when one reaches `possible`, not_visible when every
    question is absent, else kept."""
    from . import calibrate
    sure, possible = real_thresholds()
    got = {}
    for key, (rule_id, ask_key) in index.items():
        a = answers.get(key)
        if a:
            choice = {k: a["probabilities"].get(k, 0.0) for k in ("kept", "broken", "absent", "cannot_show")}
            p = calibrate.real_p_confirmed_no_second("%s.%s" % (rule_id, ask_key), choice)
            got.setdefault(rule_id, {})[ask_key] = (p, choice)
    verdicts = {}
    for rule_id in data.rules():
        if rule_id in skipped:
            verdicts[rule_id] = {"v": "not_visible", "p": 1.0, "yes": {}, "cut": {}, "facts": [], "why": skipped[rule_id], "real": {}}
            continue
        qs = got.get(rule_id)
        if not qs:
            verdicts[rule_id] = {"v": "not_visible" if rule_id in all_rules() and not all_rules()[rule_id].get("ask") else "unsure", "p": 0.0, "yes": {}, "cut": {}, "facts": facts.get(rule_id, []), "real": {}}
            continue
        ps = {k: p for k, (p, _) in qs.items()}
        top = max(ps.values())
        absent = all(c["absent"] + c["cannot_show"] >= 0.6 for _, c in qs.values())
        v = "not_visible" if absent else "broken" if top >= sure else "unsure" if top >= possible else "kept"
        verdicts[rule_id] = {"v": v, "p": round(top if v == "broken" else 1 - top if v == "kept" else 1.0 if v == "not_visible" else max(top, 1 - top), 4),
                             "yes": {k: round(1 - p, 4) for k, p in ps.items()}, "cut": {k: round(1 - possible, 4) for k in ps},
                             "facts": facts.get(rule_id, []), "real": {k: round(p, 4) for k, p in ps.items()}}
    return verdicts


BUSY = 1.0                 # the whole-page mark "calm" (of 3) under which density and space rules that came out kept are asked again
BUSY_RULES = ("DENS-", "SPACE-")
BUSY_ASK = "This screen was judged busy. Look for the parts that crowd it, and answer kept only when none does. "


def busy_again(decider, block, screen, answers, index, facts, skipped, entries=None):
    """When the page mark calm is under BUSY, each density or space question that came out kept under p 0.90 is asked once more, with the
    picture and the words that the screen was judged busy. A question the model then breaks (p of `possible` or more) replaces its first
    answer; every other answer stands. Returns (answers, number of questions asked again)."""
    from . import calibrate
    calm = ((getattr(screen, "marks", None) or {}).get("calm") or {}).get("v")
    if calm is None or calm >= BUSY:
        return answers, 0
    entries = entries or all_rules()
    first = real_verdicts(answers, index, facts, skipped, screen)
    questions = {}
    for key, (rule_id, ask_key) in index.items():
        v = first.get(rule_id, {})
        ask = next((a for a in (entries.get(rule_id) or {}).get("ask", []) if a["key"] == ask_key), None)
        if rule_id.startswith(BUSY_RULES) and v.get("v") == "kept" and v.get("p", 1) < 0.90 and ask:
            questions[key] = {"type": "choice", "instructions": BUSY_ASK + ask["q"] + " Which of these fits this screen?",
                              "criteria": {"kept": ask["yes"], "broken": ask["no"], "absent": ABSENT_TEXT, "cannot_show": CANNOT_TEXT}}
    if not questions:
        return answers, 0
    again = request(decider, [block], questions)
    possible = real_thresholds()[1]
    merged = dict(answers)
    for key, a in again.items():
        choice = {k: a["probabilities"].get(k, 0.0) for k in ("kept", "broken", "absent", "cannot_show")}
        if calibrate.real_p_confirmed_no_second("%s.%s" % index[key], choice) >= possible:
            merged[key] = a
    return merged, len(questions)


def decide_real(decider, picture, screen, drawn, arm, on_verdicts):
    questions, index, facts, skipped = build_real_questions(screen)
    block = image_input(picture, 90)
    block["resolution"] = "ultra_high"
    start = time.time()
    answers = request(decider, [block], questions)
    answers, asked_again = busy_again(decider, block, screen, answers, index, facts, skipped)
    request1 = round(time.time() - start, 2)
    decision = Decision(verdicts=real_verdicts(answers, index, facts, skipped, screen), raw=answers, skipped=skipped, tokens=decider.tokens,
                        times={"request1": request1, "busy_again": asked_again})
    if on_verdicts:
        on_verdicts(decision)
    start = time.time()
    decision.places = find_elements(decider, picture, screen, drawn, decision, arm)
    decision.times["request2"] = round(time.time() - start, 2)
    return decision


def decide_calibrated(decider, picture, screen, drawn, arm, on_verdicts):
    """One request with A, B and C for every rule on the picture alone (the tagged screen and the boxes add nothing, tested by
    tune-pairs); the verdict and its probability come from engine.calibrate."""
    questions, index, facts = build_calibrated_questions(screen)
    start = time.time()
    answers = request(decider, [{"type": "text", "text": "The screen."}, image_input(picture)], questions)
    request1 = round(time.time() - start, 2)
    decision = Decision(verdicts=calibrated_verdicts(answers, index, facts, screen), raw=answers, tokens=decider.tokens, times={"request1": request1})
    if on_verdicts:
        on_verdicts(decision)
    start = time.time()
    decision.places = find_elements(decider, picture, screen, drawn, decision, arm)
    decision.times["request2"] = round(time.time() - start, 2)
    return decision


def find_elements(decider, picture, screen, drawn, decision, arm=None):
    """Second request: which elements break THIS question, for each failed question whose facts name no offender.
    {"RULE.key": [(element id, probability)]}; a question with offenders from its facts needs no call."""
    entries = all_rules()
    questions, candidates = {}, {}
    for rule_id, v in decision.verdicts.items():
        failed = failed_questions(v)
        if not failed:
            continue
        entry = entries.get(rule_id) or {}
        by_question = facts_by_question(v, failed, rule_id)
        about = entry.get("about") or ()
        for key in failed:
            if any(screen.get(i) for f in by_question[key] for i in f.at):
                continue
            pool = [e.id for e in screen.elements if (not about or e.kind in about or e.level in about) and e.level != "atom" and e.kind != "media"][:MAX_ELEMENT_CHOICES]
            if not pool:
                continue
            ask = next((a for a in entry.get("ask", []) if a["key"] == key), None)
            reason = ask["no"] if ask else data.rules()[rule_id]["title"]
            qid = data.safe_key("where__%s__%s" % (rule_id, key))[:64]
            candidates[qid] = ("%s.%s" % (rule_id, key), pool)
            questions[qid] = {
                "type": "choice",
                "instructions": "On this screen: %s Which element shows that most clearly? Choose the element that breaks it most." % reason,
                "criteria": {**{data.safe_key(i): "%s: %s%s" % (i, screen.get(i).kind, ' "%s"' % screen.get(i).text[:40] if screen.get(i).text else "") for i in pool},
                             WHOLE: "No single element: the whole screen."}}
    if not questions:
        return {}
    inputs = build_inputs(picture, screen, drawn, with_cutouts=False, with_tagged=arm.tagged if arm else True)
    answers = request(decider, inputs, questions)
    places = {}
    for qid, (name, pool) in candidates.items():
        answer = answers.get(qid)
        if not answer:
            continue
        by_key = {data.safe_key(i): i for i in pool}
        ranked = sorted(((by_key[k], p) for k, p in answer["probabilities"].items() if k in by_key), key=lambda kv: -kv[1])
        if answer["probabilities"].get(WHOLE, 0) > (ranked[0][1] if ranked else 0):
            places[name] = []                       # the model says: no one element, the whole screen
            continue
        places[name] = [(i, round(p, 3)) for i, p in ranked[:4] if p >= 0.2] or ranked[:1]
    return places
