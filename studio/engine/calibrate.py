"""One verdict for one rule on one picture, with a true probability. Data: engine/rules/cutoffs.json (written by tune/calib_final.py).

    verdict(rule_id, answers, facts, prior=0.5) -> {"v": "broken" | "kept" | "unsure", "p": float}

`answers` holds the raw yes of the decision model for that rule on that picture:
    {"A": yes of today's question (engine/data.rule_question) on the picture alone,
     "B": yes of the same question with the facts of the rule in its text ("Measured on this screen: ..."),
     "C": [yes of each question of the rule's entry, with the facts in its text]}
    (each yes is P(follows) / (P(follows) + P(breaks)) for the choice question, P(yes) for a yes/no question; a missing one is left out).
`facts` is the list of `Fact` of the rule on the tagged screen ([] when there are none).
p is the probability that the verdict is right: of 100 verdicts "broken" at p 0.9, about 90 are right, and the same for "kept".
For "unsure" it is the probability of the likelier side. The data was calibrated on held-back templates with half of the pictures broken;
`prior` is the share of broken pictures that you expect (0.5 keeps the data's), and the probability is moved to it by Bayes' rule.
A rule in `set_aside` (it did not separate a broken from a clean picture on held-back templates) is always "unsure"."""
import json
import math
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent / "rules" / "cutoffs.json"


@lru_cache(maxsize=1)
def model():
    return json.loads(DATA.read_text(encoding="utf-8"))


def _logit(y, eps):
    y = min(max(float(y), eps), 1 - eps)
    return math.log(y / (1 - y))


def _sigmoid(z):
    return 1 / (1 + math.exp(-max(min(z, 30.0), -30.0)))


def p_broken(rule_id, answers, facts, prior=0.5):
    """Calibrated probability that the picture breaks the rule."""
    m = model()
    eps = m["eps"]
    a = answers.get("A")
    b = answers.get("B", a)
    c = [y for y in (answers.get("C") or []) if y is not None]
    if a is None:
        a = b if b is not None else (min(c) if c else 0.5)
    if b is None:
        b = a
    c_low = min(c) if c else a
    c_mean = sum(c) / len(c) if c else a
    nfail = sum(1 for f in facts if getattr(f, "holds", None) is False)
    x = [1.0, _logit(a, eps), _logit(b, eps), _logit(c_low, eps), _logit(c_mean, eps), float(min(nfail, 3)), float(nfail > 0), float(len(facts) > 0)]
    z = sum(w * v for w, v in zip(m["weights"], x)) + m["rule_intercepts"].get(rule_id, 0.0)
    q = _sigmoid(z)
    z2 = m["platt"][0] + m["platt"][1] * _logit(q, eps)
    if prior != m["prior_broken_in_data"]:
        z2 += math.log(prior / (1 - prior)) - math.log(m["prior_broken_in_data"] / (1 - m["prior_broken_in_data"]))
    return _sigmoid(z2)


def verdict(rule_id, answers, facts, prior=0.5):
    m = model()
    p = p_broken(rule_id, answers, facts, prior)
    if rule_id in m["set_aside"]:
        return {"v": "unsure", "p": round(max(p, 1 - p), 4)}
    # the two thresholds were set at the data's prior: move them with the prior in odds
    shift = math.log(prior / (1 - prior)) - math.log(m["prior_broken_in_data"] / (1 - m["prior_broken_in_data"]))
    hi = _sigmoid(math.log(m["broken_at"] / (1 - m["broken_at"])) + shift)
    lo = _sigmoid(math.log(m["kept_at"] / (1 - m["kept_at"])) + shift)
    if p >= hi:
        return {"v": "broken", "p": round(p, 4)}
    if p <= lo:
        return {"v": "kept", "p": round(1 - p, 4)}
    return {"v": "unsure", "p": round(max(p, 1 - p), 4)}


def main_part_weight(boxes, size):
    """1.0 up to 1 + main_bonus: how much of the rule's elements (the area of their boxes) lies on the main part of the screen,
    right of the left menu and under the top bar. No boxes (a rule about the whole screen): 1.0."""
    sc = model()["score"]
    if not boxes:
        return 1.0
    width, height = size
    inside = total = 0.0
    for x0, y0, x1, y1 in boxes:
        area = max(x1 - x0, 1.0) * max(y1 - y0, 1.0)
        total += area
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        inside += area * (cx > sc["main_from_x"] * width and cy > sc["main_from_y"] * height)
    return 1.0 + sc["main_bonus"] * inside / total


def page_score(rules):
    """The score of a screen, 0 to 100, from the verdicts of its rules.

    rules: {rule id: {"v": verdict, "p": probability that it is broken (calibrate.p_broken), "w": weight 1 to 3, "place": 1.0 to 1.5 (main_part_weight)}}
    Only the rules that were calibrated on held-back templates and not set aside count, and only with the verdict broken.
    damage D = sum of weight * place * ((p - p0) / (1 - p0)) ** k over them;  score = 100 * exp(-D / tau).
    No broken rule: exactly 100. More faults, more damage, a lower score. The missing points 100 - score are shared over the broken rules
    in proportion to their damage, so score + sum(points) = 100.  Returns {"score": float, "points": {rule id: float}}."""
    m = model()
    sc = m["score"]
    counted = set(m["rule_intercepts"]) - set(m["set_aside"])
    damage = {}
    for rid, r in rules.items():
        if rid in counted and r.get("v") == "broken" and r["p"] > sc["p0"]:
            damage[rid] = r.get("w", 2) * r.get("place", 1.0) * ((r["p"] - sc["p0"]) / (1 - sc["p0"])) ** sc["k"]
    total = sum(damage.values())
    if total <= 0:
        return {"score": 100.0, "points": {}}
    score = 100.0 * math.exp(-total / sc["tau"])
    missing = 100.0 - score
    return {"score": score, "points": {rid: missing * d / total for rid, d in damage.items()}}


# ---- real screens: one question of the truth set (RULE.key) ---------------------------------------------------------------------------------

def real_p_confirmed(key, choice, second=None):
    """Probability that at least one careful reader of the screen says 'broken' to this question (calibrated on left-out real screens).

    key:    the question, "RULE.askkey" (the ask keys of engine/rules)
    choice: the four-option answer of the decision model at ultra_high resolution:
            {"kept": p, "broken": p, "absent": p, "cannot_show": p}  (criteria: the yes text, the no text, "the thing is not on this screen", "one picture cannot show it")
    second: the second look, "broken" | "kept" | "absent" | "cannot_show", or None when the question was not among the 150 with the highest P(broken)
    The model also uses the question's own rates on 12 real screens (its pooled prior)."""
    r = model()["real"]
    eps = model()["eps"]
    q = r["questions"].get(key)
    n = q["n"] if q else 0
    conf = (q["confirmed"] if q else 0) + 0.5
    absent = (q["absent"] if q else 0) + 0.5
    b = choice.get("broken", 0.5)
    a = choice.get("absent", 0.0) + choice.get("cannot_show", 0.0)
    sb = {"broken": 0.9, "kept": 0.1, "absent": 0.1, "cannot_show": 0.3}.get(second, 0.5)
    sa = {"absent": 0.9, "cannot_show": 0.5}.get(second, 0.1 if second else 0.5)
    x = [1.0, _logit(b, eps), _logit(a, eps), _logit(sb, eps), _logit(sa, eps), _logit(conf / (n + 2.0), eps), _logit(absent / (n + 2.0), eps)]
    return _sigmoid(sum(w * v for w, v in zip(r["weights"], x)))


def real_verdict(key, choice, second=None, show="0.8"):
    """{"v": "broken" | "kept" | "absent" | "unsure", "p": probability that the verdict is right}.
    broken when p_confirmed reaches the threshold that gave `show` (0.9, 0.8, 0.7 or 0.6) of the called questions confirmed on left-out screens.
    absent when the choice and the second look both say the thing is not on the screen. kept when p_confirmed is below 0.15."""
    r = model()["real"]
    p = real_p_confirmed(key, choice, second)
    absent_p = choice.get("absent", 0.0) + choice.get("cannot_show", 0.0)
    if absent_p >= 0.6 and second in (None, "absent", "cannot_show"):
        return {"v": "absent", "p": round(absent_p, 4)}
    if p >= r["points_on_left_out_screens"][show]["threshold"]:
        return {"v": "broken", "p": round(p, 4)}
    if p < 0.15:
        return {"v": "kept", "p": round(1 - p, 4)}
    return {"v": "unsure", "p": round(max(p, 1 - p), 4)}


# ---- the whole page: level 0 to 1 from one request with reference pages (tune/whole.py) -------------------------------------------------------

WHOLE_LEVELS = {"l1_top": 1.0, "l2_good": 0.75, "l3_fair": 0.5, "l4_weak": 0.25, "l5_rejected": 0.0}
WHOLE_TOP, WHOLE_LOW, WHOLE_POWER = 0.88, 0.4, 0.5      # fitted on 24 pictures and 5 templates with 0 to 20 faults


def whole_level(probabilities):
    """Level of the page, 0 to 1: the probability-weighted value of the five named levels of the choice answer."""
    return sum(WHOLE_LEVELS[k] * v for k, v in probabilities.items() if k in WHOLE_LEVELS)


def whole_score(level):
    """0 to 100 from the level: 100 at the top level (0.88 or more), 0 at 0.4 or less."""
    x = max(0.0, min(1.0, (level - WHOLE_LOW) / (WHOLE_TOP - WHOLE_LOW)))
    return 100.0 * x ** WHOLE_POWER


def joint_score(level, rules):
    """The score of a page from both parts: whole = whole_score(level); the missing points 100 - score are split between one line for the
    whole page (share 1 - kept, where kept = whole/100) and the broken rules in proportion to their damage; page_score(rules) is the rule part.
    No broken rule and top level: exactly 100. Returns {"score", "whole_points", "points": {rule: pts}}."""
    w = whole_score(level)
    r = page_score(rules)
    score = w * r["score"] / 100.0
    missing = 100.0 - score
    whole_loss = 100.0 - w
    rule_loss = w * (100.0 - r["score"]) / 100.0
    tot = whole_loss + rule_loss
    if tot <= 0:
        return {"score": 100.0, "whole_points": 0.0, "points": {}}
    pts = {k: missing * (rule_loss * v / max(100.0 - r["score"], 1e-12)) / tot for k, v in r["points"].items()}
    return {"score": score, "whole_points": missing * whole_loss / tot, "points": pts}


def real_p_confirmed_no_second(key, choice):
    """Like real_p_confirmed, with the weights fitted WITHOUT the second look (real.no_second). Use this when second look is off.
    "sure" (real.no_second.sure, 80 of 100 confirmed on left-out screens) and "possible" (real.no_second.possible, 50 of 100) are thresholds on this p."""
    r = model()["real"]
    ns = r["no_second"]
    eps = model()["eps"]
    q = r["questions"].get(key)
    n = q["n"] if q else 0
    x = [1.0, _logit(choice.get("broken", 0.5), eps), _logit(choice.get("absent", 0.0) + choice.get("cannot_show", 0.0), eps),
         _logit(((q["confirmed"] if q else 0) + 0.5) / (n + 2.0), eps), _logit(((q["absent"] if q else 0) + 0.5) / (n + 2.0), eps)]
    return _sigmoid(sum(w * v for w, v in zip(ns["weights"], x)))


def real_verdict_no_second(key, choice):
    """{"v": "sure" | "possible" | "kept" | "absent" | "set_aside", "p"}: sure = p >= real.no_second.sure, possible = p >= real.no_second.possible."""
    r = model()["real"]
    ns = r["no_second"]
    if key in r.get("set_aside", []):
        return {"v": "set_aside", "p": 0.0}
    p = real_p_confirmed_no_second(key, choice)
    if choice.get("absent", 0.0) + choice.get("cannot_show", 0.0) >= 0.6:
        return {"v": "absent", "p": round(choice.get("absent", 0.0) + choice.get("cannot_show", 0.0), 4)}
    return {"v": "sure" if p >= ns["sure"] else "possible" if p >= ns["possible"] else "kept", "p": round(p, 4)}
