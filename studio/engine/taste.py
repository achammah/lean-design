"""Tune, the engine side: a person's taste as weights of the score (docs/TUNE.md, "Engine").

    features(reading)                 -> (faults, strengths)
    loss(reading, weights, gains)     -> the loss of a reading under a profile
    score(reading, profile=None)      -> the score of engine/score.py computed from that loss; profile None gives today's score exactly
    points(reading, rule_ids, profile=None), gain(reading, rule_ids, profile=None)   follow the same weights
    fit(picks, readings, prior, groups=5, seed=17) -> {"weights", "gains", "picks", "agreement": {"mine", "prior", "n"}, ...}

A reading is {"verdicts": {rule id: {"v", "p"}}}. A profile is {"weights": {rule: w}, "gains": {rule: g}}. Pure functions, plain numpy,
no network, no file writes. The faults are those of engine/score.py (weight * p * cost of the verdict); the strengths are the kept rules
that are sure (p of STRENGTH_P or more)."""
import numpy as np

from . import data, score as scoring

STRENGTH_P = 0.90                      # a kept rule counts as a strength from this p on (docs/TUNE.md, constants)
PENALTIES = (0.001, 0.01, 0.1, 1, 10)       # the strength of the pull to the prior, chosen on designs held out inside the training part
MIN_PICKS = 30                         # under this many standing picks the prior stays
WEIGHT_RANGE = (0.25, 4.0)             # a fitted weight stays within a quarter and four times its default: a fault stays a fault
POOLS = (1.0, 10.0)                    # pulls toward the family mean, in times the penalty; None (no pooling) is the other candidate
GAIN_PULLS = (1.0, 100.0, 1000.0)      # how much harder the penalty pulls a gain to 0 than a weight to its start; chosen on held-out designs
WEIGHT_PULL = 1.0                      # how hard the penalty holds a weight to its family's mean change (the family itself moves freely)
GAIN_PULL = 100.0                       # how much harder the penalty pulls a gain to 0 than a weight to its prior
BOOSTS = (1.0, 4.0, 16.0)             # the logistic temperature grid, in steps per mean loss difference of the picks, chosen on held-out designs like the penalty
SCALE_BOOST = 16.0                     # the logistic temperature, in steps per mean loss difference of the picks: a person's picks are close to a strict order
GAIN_MAX = 3.0                         # a gain is at most the largest default weight
GAIN_SHARE = 0.5                       # the gains applied to one design take away at most this share of its fault loss: no fault disappears behind strengths
# The penalty is measured in units of each parameter's own default (a weight's relative change, a gain over GAIN_MAX), so its grid needs no constant tuned on picks.
USABLE_MEDIAN_MOVE = 10                # a profile is usable when the median score moves by at most this many points,
POWER_RANGE = (1.0, 8.0)               # the curve of a profile keeps its power inside this range (the default curve has 3.55); outside it the default power stays
USABLE_TOP_SHARE = 0.05                # the share of scores at 99 or more grows by at most this,
USABLE_AGREEMENT = 0.5                 # and the profile picks right on at least half of the picks it did not see: the coin level (a profile below it is worse than a toss)
TOP_SCORE = 99                         # (a score from here on counts as top)
ITERATIONS = 600
SELECT_ITERATIONS = 250                # the fits that only compare settings on held-out designs stop earlier
RATE = 0.05
DEFAULT_WEIGHT = 2                     # engine/score.py: a rule with no weight counts 2


def default_weights():
    return {r: v["weight"] for r, v in data.rules().items()}


# ---------------------------------------------------------------- the score under a profile
def features(reading):
    """(faults, strengths): faults[rule] = p * cost of the verdict as engine/score.py, strengths[rule] = p of a kept rule at STRENGTH_P or more."""
    faults, strengths = {}, {}
    for rule_id, verdict in (reading.get("verdicts") or {}).items():
        cost = scoring.COST.get(verdict["v"], 0.0)
        faults[rule_id] = verdict["p"] * cost
        strengths[rule_id] = verdict["p"] if verdict["v"] == "kept" and verdict["p"] >= STRENGTH_P else 0.0
    return faults, strengths


def _profile(profile):
    if profile is None:
        return default_weights(), {}
    return profile.get("weights") or default_weights(), profile.get("gains") or {}


def loss(reading, weights=None, gains=None):
    """sum(weights[rule] * faults[rule]) minus sum(gains[rule] * strengths[rule]), where the gains take away at most GAIN_SHARE of the first sum. With
    the default weights and no gains it is the loss of engine/score.py."""
    weights = default_weights() if weights is None else weights
    faults, strengths = features(reading)
    value = sum(weights.get(r, DEFAULT_WEIGHT) * f for r, f in faults.items())
    taken = sum((gains or {}).get(r, 0.0) * s for r, s in strengths.items())
    return max(0.0, value - min(taken, GAIN_SHARE * value))              # the strengths take away at most half of the fault loss


def _applying(reading):
    return sum(1 for v in (reading.get("verdicts") or {}).values() if v["v"] in scoring.COST)


def _curve(value, profile):
    """The scale of a score: the curve of the profile when it has one ({"scale", "power"}), else the default curve of engine/score.py."""
    c = (profile or {}).get("curve")
    if not c:
        return scoring.curve(value)
    return 100.0 / (1.0 + (value / c["scale"]) ** c["power"])


def exact(reading, profile=None):
    """The score before rounding, or None when no rule applies."""
    if not _applying(reading):
        return None
    weights, gains = _profile(profile)
    return _curve(loss(reading, weights, gains), profile)


def curve_for(readings, weights, gains):
    """The curve {"scale", "power"} that keeps the scale of the scores under these weights: on the reference readings the median score and the share of
    scores at TOP_SCORE or more equal those under the default weights. Weights set the order, the curve sets the level. Closed form: with c = 100/median - 1,
    d = 100/(TOP_SCORE - 0.5) - 1, L50 the median loss and Lq the loss at the top share, power = ln(c/d) / ln(L50/Lq), scale = L50 / c^(1/power);
    the power stays within POWER_RANGE; with no top share or no median to match, the default power stays and the scale comes from the median alone.
    None when the default curve already is the answer (no reading applies, or the median score is 100 or 0)."""
    ids = [i for i in sorted(readings) if _applying(readings[i])]
    if not ids:
        return None
    base = np.array([scoring.score(readings[i]["verdicts"], default_weights()) for i in ids], dtype=float)
    median = float(np.median(base))
    if median <= 0 or median >= 100:
        return None
    losses = np.array([loss(readings[i], weights, gains) for i in ids])
    l50, top = float(np.median(losses)), float(np.mean(base >= TOP_SCORE))
    if l50 <= 0:
        return None
    c, d = 100.0 / median - 1.0, 100.0 / (TOP_SCORE - 0.5) - 1.0
    power = scoring.CALIBRATION["steepness"]
    if top > 0:
        lq = float(np.quantile(losses, top))
        if 0 < lq < l50 and c > d:
            power = float(np.log(c / d) / np.log(l50 / lq))
            if not POWER_RANGE[0] <= power <= POWER_RANGE[1]:
                power = float(np.clip(power, *POWER_RANGE))
    return {"scale": float(l50 / c ** (1.0 / power)), "power": power}


def score(reading, profile=None):
    """The score of the reading under the profile; profile None is today's score of engine/score.py, exactly."""
    if profile is None:
        return scoring.score(reading.get("verdicts") or {}, default_weights())
    value = exact(reading, profile)
    return None if value is None else int(round(value))


def points(reading, rule_ids, profile=None):
    """The share of 100 - score that belongs to these rules (unrounded), in proportion to their weighted faults: the points of all the faulty rules add up to 100 - score."""
    weights, gains = _profile(profile)
    faults, _ = features(reading)
    total = sum(weights.get(r, DEFAULT_WEIGHT) * f for r, f in faults.items())
    value = loss(reading, weights, gains)
    if not _applying(reading) or total <= 0 or value <= 0:
        return 0.0
    mine = sum(weights.get(r, DEFAULT_WEIGHT) * faults.get(r, 0.0) for r in set(rule_ids))
    return (100.0 - _curve(value, profile)) * mine / total


def gain(reading, rule_ids, profile=None):
    """How many whole points the rounded score rises when these rules are fixed, under the profile."""
    before = score(reading, profile)
    after = score({"verdicts": scoring.after_fixing(reading.get("verdicts") or {}, rule_ids)}, profile)
    return 0 if before is None or after is None else after - before


# ---------------------------------------------------------------- the fit
def standing(picks):
    """The picks that stand: an undo line removes the last standing pick; a skip (no winner) is no pick."""
    out = []
    for row in picks:
        if row.get("undo"):
            if out:
                out.pop()
        else:
            out.append(row)
    return [r for r in out if r.get("winner") in (r.get("a"), r.get("b")) and r.get("a") != r.get("b")]


def _matrices(readings, ids):
    rules = sorted({r for i in ids for r in readings[i]["verdicts"]})
    index = {r: k for k, r in enumerate(rules)}
    F = np.zeros((len(ids), len(rules)))
    S = np.zeros((len(ids), len(rules)))
    for row, i in enumerate(ids):
        faults, strengths = features(readings[i])
        for r, v in faults.items():
            F[row, index[r]] = v
        for r, v in strengths.items():
            S[row, index[r]] = v
    return rules, F, S


def _optimise(F, S, win, lose, w0, lo, hi, penalty, boost=None, family=None, pool=1.0, gain_pull=None, iterations=None):
    """Projected Adam on  mean log(1 + exp(-scale * (L[lose] - L[win]))) + penalty * (mean relative weight change^2 + mean (gain / GAIN_MAX)^2), with
    L = max(GAIN_SHARE * F.w, F.w - S.g) the loss of a design; w stays within [lo, hi] and g within [0, GAIN_MAX]."""
    n, r = F.shape
    theta = np.concatenate([np.clip(w0, lo, hi), np.zeros(r)])
    lower, upper = np.concatenate([lo, np.zeros(r)]), np.concatenate([hi, np.full(r, GAIN_MAX)])
    prior = theta.copy()
    unit = np.concatenate([np.maximum(w0, 1e-6), np.full(r, GAIN_MAX)])
    start = F @ prior[:r]
    scale = (SCALE_BOOST if boost is None else boost) / (float(np.mean(np.abs(start[lose] - start[win]))) or 1.0)       # loss differences on the scale of one logistic step
    pull = np.concatenate([np.full(r, pool if family is not None else 1.0), np.full(r, GAIN_PULL if gain_pull is None else gain_pull)])
    active = (np.abs(F).sum(axis=0) > 0).astype(float)
    m, v = np.zeros_like(theta), np.zeros_like(theta)
    for step in range(1, (ITERATIONS if iterations is None else iterations) + 1):
        fw, sg = F @ theta[:r], S @ theta[r:]
        capped = sg > GAIN_SHARE * fw
        loss_ = np.where(capped, GAIN_SHARE * fw, fw - sg)
        margin = scale * (loss_[lose] - loss_[win])
        weight = -1.0 / (1.0 + np.exp(np.clip(margin, -30, 30)))
        coef = np.bincount(lose, weight, n) - np.bincount(win, weight, n)       # d objective / d loss of each design
        grad = np.concatenate([scale * (coef * np.where(capped, GAIN_SHARE, 1.0)) @ F, -scale * (coef * ~capped) @ S]) / max(len(win), 1)
        pulled = prior
        if family is not None:                        # partial pooling: a weight is pulled to its start times the mean change of its family (rules named alike)
            ratio = theta[:r] / np.maximum(w0, 1e-6)
            mean = np.bincount(family, ratio * active, family.max() + 1) / np.maximum(np.bincount(family, active, family.max() + 1), 1)
            pulled = np.concatenate([np.clip(w0 * np.where(active > 0, mean[family], 1.0), lo, hi), prior[r:]])
        grad += penalty * 2 * (theta - pulled) * pull / unit ** 2 / r
        m = 0.9 * m + 0.1 * grad
        v = 0.999 * v + 0.001 * grad * grad
        theta = np.clip(theta - RATE * (m / (1 - 0.9 ** step)) / (np.sqrt(v / (1 - 0.999 ** step)) + 1e-8), lower, upper)
    return theta[:r], theta[r:], scale


def _index(picks, index):
    win = np.array([index[p["winner"]] for p in picks], dtype=int)
    lose = np.array([index[p["b"] if p["winner"] == p["a"] else p["a"]] for p in picks], dtype=int)
    return win, lose


def _design_loss(F, S, w, g):
    fw = F @ w
    return np.maximum(GAIN_SHARE * fw, fw - S @ g)


def _hits(F, S, w, g, win, lose):
    """How many picks have the winner at the lower loss (a tie is no hit)."""
    L = _design_loss(F, S, w, g)
    return int(np.sum(L[lose] > L[win]))


def _groups(ids, groups, seed):
    order = list(ids)
    np.random.default_rng(seed).shuffle(order)
    return {d: k % groups for k, d in enumerate(order)}


def _logloss(F, S, w, g, scale, win, lose):
    L = _design_loss(F, S, w, g)
    return float(np.mean(np.log1p(np.exp(-np.clip(scale * (L[lose] - L[win]), -30, 30)))))


def _better(a, b):
    """a beats b: more held-out picks right (by more than half a pick in a thousand), or the same share and a lower log loss."""
    return a[0] < b[0] - 5e-4 or (abs(a[0] - b[0]) <= 5e-4 and a[1] < b[1] - 1e-6)


def _held_out(F, S, win, lose, touch, w0, lo, hi, groups, family, penalty, boost, pool, gain_pull):
    total, hits, count = 0.0, 0, 0
    for k in range(groups):
        test = np.array([k in t for t in touch])
        if not test.any() or test.all():
            continue
        w, g, scale = _optimise(F, S, win[~test], lose[~test], w0, lo, hi, penalty, boost, family, pool, gain_pull, SELECT_ITERATIONS)
        total += _logloss(F, S, w, g, scale, win[test], lose[test]) * int(test.sum())
        hits += _hits(F, S, w, g, win[test], lose[test])
        count += int(test.sum())
    return (-hits / count, total / count) if count else (np.inf, np.inf)      # the share of held-out picks picked right first, the log loss to break a tie


def _choose(F, S, win, lose, touch, w0, lo, hi, groups, family=None):
    """The settings of the fit, each chosen on the picks that touch a held-out group of designs (log loss, inner cross-fit on the training part): first the
    penalty and the temperature (the logistic steps per mean loss difference), then, with those, whether a rule is pulled toward its family (none, or POOLS times
    the penalty) and how hard a gain is pulled to 0 (GAIN_PULLS). A tie keeps the first of each grid (the stronger pull, the lower temperature, pooling at one times the penalty, a gain pull of 100)."""
    best, best_value = (PENALTIES[-1], BOOSTS[0]), (np.inf, np.inf)
    for boost in BOOSTS:
        for penalty in PENALTIES:
            value = _held_out(F, S, win, lose, touch, w0, lo, hi, groups, family, penalty, boost, POOLS[0], GAIN_PULLS[1])
            if _better(value, best_value):
                best, best_value = (penalty, boost), value
    penalty, boost = best
    chosen = (POOLS[0], GAIN_PULLS[1])
    for pool in ((POOLS[0], None) + POOLS[1:]) if family is not None else (None,):
        for gain_pull in (GAIN_PULLS[1], GAIN_PULLS[0], GAIN_PULLS[2]):
            value = _held_out(F, S, win, lose, touch, w0, lo, hi, groups, family if pool is not None else None, penalty, boost, pool or 1.0, gain_pull)
            if _better(value, best_value):
                chosen, best_value = (pool, gain_pull), value
    return {"penalty": penalty, "boost": boost, "pool": chosen[0], "gain_pull": chosen[1]}


def usable(profile, readings, agreement):
    """(True/False, why): a profile is usable when, on the pool's readings, the median score moves by at most USABLE_MEDIAN_MOVE points and the share of top
    scores (99 or more) grows by at most USABLE_TOP_SHARE (the curve holds the scale), and, on picks left out of the fit (n of them), agreement.mine is at
    least USABLE_AGREEMENT plus one standard error (0.5 / sqrt(n)): no better than a coin is refused at every count; and not below agreement.prior by more than
    that standard error. The order of the scores may differ from the default order: that is what a taste is. Each reason is a sentence for the person, in
    shares of 100, with what to do."""
    ids = sorted(readings)
    base = np.array([score(readings[i]) if score(readings[i]) is not None else 0 for i in ids], dtype=float)
    mine = np.array([score(readings[i], profile) if score(readings[i], profile) is not None else 0 for i in ids], dtype=float)
    why = []
    if len(ids) < 3:
        return False, ["the site has too few designs to check your weights on yet."]
    if abs(float(np.median(mine) - np.median(base))) > USABLE_MEDIAN_MOVE:
        why.append("with your weights the usual score moves from %d to %d, which the site does not accept yet. Keep picking." % (np.median(base), np.median(mine)))
    top_base, top_mine = float(np.mean(base >= TOP_SCORE)), float(np.mean(mine >= TOP_SCORE))
    if top_mine > top_base + USABLE_TOP_SHARE:
        why.append("with your weights %d of 100 designs score 99 or more, against %d with the house weights. Keep picking." % (round(100 * top_mine), round(100 * top_base)))
    n = agreement.get("n") or 0
    if agreement.get("mine") is None or agreement.get("prior") is None or n == 0:
        why.append("the site needs more of your picks before it can check your weights. Keep picking.")
    else:
        margin = 0.5 / np.sqrt(n)                                              # one standard error of a coin toss
        if agreement["mine"] < USABLE_AGREEMENT + margin:
            why.append("your weights predict %d of your 100 picks; at this count the site needs %d. Keep picking." % (round(100 * agreement["mine"]), int(np.ceil(100 * (USABLE_AGREEMENT + margin) - 1e-9))))
        if agreement["mine"] < agreement["prior"] - margin:
            why.append("your weights predict your picks worse than the house weights (%d against %d of 100). Keep picking." % (round(100 * agreement["mine"]), round(100 * agreement["prior"])))
    return not why, why


def fit(picks, readings, prior, groups=5, seed=17):
    """The weights and gains that pick as the person did. picks: lines {a, b, winner or null, ...} and undo lines; readings: {design id: reading};
    prior: the weights to start from ({rule: w} or {"weights": ...}). Returns {"weights", "gains", "picks", "agreement": {"mine", "prior", "n"}, "fitted",
    "usable", "why"}. Weights stay within WEIGHT_RANGE of their default, gains within 0 and GAIN_MAX. agreement.mine is measured on the picks that touch
    a design held out of the fit (cross-fitted over `groups` groups of designs)."""
    defaults = default_weights()
    weights0 = dict(prior.get("weights", prior)) if isinstance(prior, dict) else dict(prior)
    for r, v in defaults.items():
        weights0.setdefault(r, v)
    stand = [p for p in standing(picks) if p["a"] in readings and p["b"] in readings]
    if len(stand) < MIN_PICKS:
        return {"weights": weights0, "gains": {}, "picks": len(stand), "agreement": {"mine": None, "prior": None, "n": 0}, "fitted": False,
                "usable": False, "why": ["you have %d of the %d picks the site needs. Keep picking." % (len(stand), MIN_PICKS)]}
    ids = sorted({d for p in stand for d in (p["a"], p["b"])})
    rules, F, S = _matrices(readings, ids)
    index = {d: k for k, d in enumerate(ids)}
    base = np.array([defaults.get(r, DEFAULT_WEIGHT) for r in rules], dtype=float)
    lo, hi = base * WEIGHT_RANGE[0], base * WEIGHT_RANGE[1]
    w0 = np.clip(np.array([weights0.get(r, DEFAULT_WEIGHT) for r in rules], dtype=float), lo, hi)
    win, lose = _index(stand, index)
    names = sorted({r.split("-")[0] for r in rules})
    family = np.array([names.index(r.split("-")[0]) for r in rules], dtype=int)      # the rules of one family (COLOR, TYPE, ...)
    group_of = _groups(ids, groups, seed)
    touch = [{group_of[p["a"]], group_of[p["b"]]} for p in stand]
    # the agreement on picks the fit did not see: each fold holds out one group of designs and is fitted without every pick that touches it
    seen, mine_hits, prior_hits, n = set(), 0, 0, 0
    for k in range(groups):
        test = np.array([k in t for t in touch])
        if not test.any() or test.all():
            continue
        train = ~test
        c = _choose(F, S, win[train], lose[train], [t for t, keep in zip(touch, train) if keep], w0, lo, hi, groups, family)
        w, g, _ = _optimise(F, S, win[train], lose[train], w0, lo, hi, c["penalty"], c["boost"], family if c["pool"] is not None else None, c["pool"] or 1.0, c["gain_pull"])
        fresh = np.array([i for i in np.flatnonzero(test) if i not in seen], dtype=int)
        seen.update(int(i) for i in fresh)
        if len(fresh):
            mine_hits += _hits(F, S, w, g, win[fresh], lose[fresh])
            prior_hits += _hits(F, S, w0, np.zeros(len(rules)), win[fresh], lose[fresh])
            n += len(fresh)
    c = _choose(F, S, win, lose, touch, w0, lo, hi, groups, family)
    penalty, boost = c["penalty"], c["boost"]
    w, g, _ = _optimise(F, S, win, lose, w0, lo, hi, penalty, boost, family if c["pool"] is not None else None, c["pool"] or 1.0, c["gain_pull"])
    out_weights = dict(weights0)
    out_weights.update({r: float(round(x, 4)) for r, x in zip(rules, w)})
    gains = {r: float(round(x, 4)) for r, x in zip(rules, g) if x > 0}
    agreement = {"mine": round(mine_hits / n, 4) if n else None, "prior": round(prior_hits / n, 4) if n else None, "n": n}
    profile = {"weights": out_weights, "gains": gains, "curve": curve_for(readings, out_weights, gains)}
    ok, why = usable(profile, readings, agreement)
    return {**profile, "picks": len(stand), "fitted": True, "penalty": penalty, "boost": boost, "pooling": c["pool"], "gain_pull": c["gain_pull"], "agreement": agreement, "usable": ok, "why": why}
