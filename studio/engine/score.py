"""The score of a screen, 0 to 100, on the scale in engine/calibration.json.

    loss  = sum of  weight * p * cost   over the rules of the screen
    score = 100 / (1 + (loss / loss_half) ** steepness)

cost: 1 for a broken rule, 0.5 for a partly kept one, `unsure_cost` (0.70, the share of unsure rules that readers
confirm) for an unsure one, 0 for a kept one. weight is 1, 2 or 3 and p the probability of the verdict.
Kept rules cost nothing and the loss does not grow or shrink with their number, so a page with no fault and no
unsure rule scores 100, and a page whose faults add up to `loss_half` scores 50.
A screen with no rule judged broken, partly, kept or unsure has no score: the function returns None.
A verdict that carries `disqualifying: true` with a measured `figure` and its `limit` caps the score (`ceiling`): 79 at the limit, 60 at twice the limit.

Fixing a fault (or an unsure rule) lowers the loss, so it never lowers the score.
points(rules) is the share of the lost points (100 - score) that belongs to these rules, in proportion to their
loss, so the points of rules that share no rule add up to 100 - score before rounding. The score is steep in the
middle, so fixing one change alone raises the score by more than its points: `gain` gives that exact rise."""
import json
import os

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "calibration.json"), encoding="utf-8") as _f:
    _FILE = json.load(_f)
    CALIBRATION = _FILE["constants"]
    CANDIDATES = _FILE.get("candidates", {})
CEILING = _FILE["ceiling"]

COST = {"broken": 1.0, "partly": CALIBRATION["partly_cost"], "unsure": CALIBRATION["unsure_cost"], "kept": 0.0}


def loss_of(verdict, weight):
    """What one rule costs: weight * p * cost of its verdict (0 for kept and not_visible). A verdict with a `loss` carries a loss that a measure of the
    screen gives (crowding, a layer that holds little: calibration.json `measured_losses`): that figure is its cost."""
    if "loss" in verdict and verdict["v"] in COST:
        return float(verdict["loss"])
    return weight * verdict["p"] * COST.get(verdict["v"], 0.0)


def counted(verdicts):
    """The rules that cost points. All of them, unless `constants.cost_rule` in calibration.json is "measured_only" (candidates.measured_only): then only a rule
    that rests on a measured figure (`measured_rules`); every opinion of the model costs 0 and stays a change "To check"."""
    if CALIBRATION.get("cost_rule") == "measured_only":
        return measured_rules(verdicts)
    return None


def totals(verdicts, weights):
    """(loss, number of rules the score is made of): the loss of the screen and how many rules apply."""
    loss, applying = 0.0, 0
    only = counted(verdicts)
    for rule_id, verdict in verdicts.items():
        if verdict["v"] not in COST:
            continue
        applying += 1
        if only is None or rule_id in only:
            loss += loss_of(verdict, weights.get(rule_id, 2))
    return loss, applying


def curve(loss, constants=None):
    """The scale: 100 for no loss, 50 at `loss_half`, falling faster the nearer it comes to it."""
    c = constants or CALIBRATION
    return 100.0 / (1.0 + (loss / c["loss_half"]) ** c["steepness"])


def ceiling_of(verdict):
    """The ceiling one verdict sets, or None. A verdict that carries `disqualifying: true`, is broken or partly kept and has a measured `figure` and its `limit` (both numbers,
    limit above 0) with the figure at or over the limit caps the score at `at_limit` (79) at the limit, falling by a straight line to `at_double` (60) at twice the limit."""
    if not verdict.get("disqualifying") or verdict.get("v") not in ("broken", "partly"):
        return None
    figure, limit = verdict.get("figure"), verdict.get("limit")
    if isinstance(figure, bool) or isinstance(limit, bool) or not isinstance(figure, (int, float)) or not isinstance(limit, (int, float)) or limit <= 0 or figure < limit:
        return None
    top, bottom = CEILING["at_limit"], CEILING["at_double"]
    return max(bottom, top - (top - bottom) * (min(float(figure), 2.0 * limit) / limit - 1.0))


def ceiling(verdicts):
    """(the lowest ceiling, the rule that sets it) over the verdicts, or None when no verdict sets one."""
    found = [(c, r) for r, v in sorted(verdicts.items()) if (c := ceiling_of(v)) is not None]
    return min(found) if found else None


def exact_without_ceiling(verdicts, weights):
    """The score before rounding with no ceiling, or None."""
    loss, applying = totals(verdicts, weights)
    return None if applying == 0 else curve(loss)


def exact(verdicts, weights):
    """The score before rounding (under the ceiling of a disqualifying fault, when there is one), or None."""
    value = exact_without_ceiling(verdicts, weights)
    cap = ceiling(verdicts)
    return value if value is None or cap is None else min(value, cap[0])


def score_without_ceiling(verdicts, weights):
    value = exact_without_ceiling(verdicts, weights)
    return None if value is None else int(round(value))


def score(verdicts, weights):
    """verdicts: {rule id: {"v": verdict, "p": probability}}, weights: {rule id: 1|2|3}. Returns an int or None."""
    value = exact(verdicts, weights)
    return None if value is None else int(round(value))


def points(verdicts, weights, rule_ids):
    """The share of 100 - score that belongs to these rules (unrounded): proportional to their loss."""
    loss, applying = totals(verdicts, weights)
    if applying == 0 or loss <= 0:
        return 0.0
    only = counted(verdicts)
    mine = sum(loss_of(verdicts[r], weights.get(r, 2)) for r in set(rule_ids) if r in verdicts and (only is None or r in only))
    return (100.0 - curve(loss)) * mine / loss


def round_points(raw):
    """Points with one decimal whose sum is the rounded sum of the raw ones (largest remainder)."""
    units = [int(x * 10) for x in raw]
    left = int(round(sum(raw) * 10)) - sum(units)
    for i in sorted(range(len(raw)), key=lambda i: -(raw[i] * 10 - units[i]))[:max(0, left)]:
        units[i] += 1
    return [u / 10 for u in units]


def after_fixing(verdicts, rule_ids):
    """The same verdicts with the given rules fixed: kept, with the same probability."""
    fixed = {k: dict(v) for k, v in verdicts.items()}
    for rule_id in rule_ids:
        if rule_id in fixed and fixed[rule_id]["v"] in ("broken", "partly", "unsure"):
            fixed[rule_id]["v"] = "kept"
    return fixed


def gain(verdicts, weights, rule_ids):
    """How many points the score rises when these rules are fixed."""
    before, after = score(verdicts, weights), score(after_fixing(verdicts, rule_ids), weights)
    return 0 if before is None or after is None else after - before


# ---------------------------------------------------------------- candidate scale `unmeasured_free` (a candidate: no reading uses it)
def measured_rules(verdicts, improvements=()):
    """The rules whose cost rests on a measured figure: a verdict that carries a measured loss (crowding, a layer that holds little), a rule named by a sure change
    (`verdict["improvement"]`, set by consolidate.build only for a change that shows a figure and its limit), or a rule in `rules` of a saved change whose
    `from` is "measured"."""
    out = {r for r, v in verdicts.items() if "loss" in v or v.get("improvement") or v.get("zone") == "both"}
    for change in improvements or ():
        if change.get("from") == "measured":
            out.update(change.get("rules") or [])
    return out


def candidate_loss(verdicts, weights, improvements=(), name="unmeasured_free"):
    """The loss under a candidate rule of cost (`calibration.json` candidates[name]): with `unmeasured_free` a remark of the model that carries no measured
    figure costs nothing; a measured fact and a measured loss cost as `loss_of` says. Returns (loss, number of rules the score is made of)."""
    if not CANDIDATES.get(name, {}).get("unmeasured_cost") == 0.0:
        raise KeyError("candidate cost rule %r is not in calibration.json" % name)
    measured = measured_rules(verdicts, improvements)
    loss, applying = 0.0, 0
    for rule_id, verdict in verdicts.items():
        if verdict["v"] not in COST:
            continue
        applying += 1
        if rule_id in measured:
            loss += loss_of(verdict, weights.get(rule_id, 2))
    return loss, applying


def candidate_exact(verdicts, weights, improvements=(), name="unmeasured_free", constants=None):
    """The candidate score before rounding, or None. `constants` (loss_half, steepness) default to the candidate's own loss_half and steepness and, where it has none, to the live ones."""
    loss, applying = candidate_loss(verdicts, weights, improvements, name)
    if applying == 0:
        return None
    c = constants or {k: CANDIDATES[name].get(k, CALIBRATION[k]) for k in ("loss_half", "steepness")}
    return curve(loss, c)
