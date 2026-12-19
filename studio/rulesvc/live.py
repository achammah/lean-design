"""A rule checked while it is written (contract part C): `draft(drafts, emit)` sends five lines, each as soon as it is known.
  1 limits    the limits read from the sentence by code
  2 measures  which known quantity each limit measures (the decision model, one choice question for each limit)
  3 near      every other rule: does it ask the opposite (against), say the same (same), must it change with this one (touches) (the decision model, three yes/no questions for each rule)
  4 lean      the clash check of the proof on the limits alone, and the ways out that the same check proved
  5 done      the seconds
Lines 2 and 3 are one request to the decision model. Line 4 is proof; lines 2 and 3 are hints with their probability. They are never mixed."""
import re, sys, threading, time

from . import limits as L, quick, read

DECISION_MODEL = "gemini-decision-2"
TOP_QUANTITIES = 70
NEAR_AT = 0.4
TOUCH_AT = 0.4
MAX_NEAR = 8
HOW = {"a": "against", "s": "same", "t": "touches"}
HOW_Q = {"a": "Take the same part of a screen and the same quality in both rules. Do the two rules then ask for opposite or incompatible things, so that no screen can follow both? Rules about different parts of a screen do not.",
         "s": "Take the same part of a screen and the same quality in both rules. Do the two rules then give the same advice, so that one of them would be redundant if the other existed?",
         "t": "Is the other rule about the same part of a screen AND the same quality as the input rule (for example both about the space between things, or both about the size of targets)? A rule about another part or another quality does not count."}
SYN = {"button": "target control tap hit press click", "buttons": "target control tap hit press click", "card": "card group item gap tile", "cards": "card group item gap tile",
       "apart": "gap space spacing between distance", "high": "height size tall", "tall": "height size", "wide": "width size", "long": "length duration", "small": "size min", "big": "size max",
       "text": "text type font size body", "label": "label word text", "labels": "label word text", "wait": "latency delay duration time", "fast": "latency duration time",
       "touch": "target tap hit size", "tap": "target tap hit size", "colour": "colour color contrast hue", "color": "colour color contrast hue", "row": "row item line", "rows": "row item line"}


def _vision():
    """The engine's own decision client (engine/vision.py). When the engine cannot be imported whole (a missing picture library), its two small files are loaded alone."""
    try:
        from engine import vision
        return vision
    except Exception:
        import importlib, os, types
        pkg = types.ModuleType("engine"); pkg.__path__ = [os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine")]
        for name in [m for m in sys.modules if m == "engine" or m.startswith("engine.")]: del sys.modules[name]
        sys.modules["engine"] = pkg
        return importlib.import_module("engine.vision")


def _post(body):
    try:
        vision = _vision()
        return vision.post(vision.DECISION_URL, body), vision.DECISION_MODEL
    except Exception as e:
        return {"error": "the decision client could not start: %s" % str(e)[:120]}, DECISION_MODEL


def _stems(text): return {w[:5] for w in re.findall(r"[a-z]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", text).lower()) if len(w) > 2}


def candidates(sentence, values, n=TOP_QUANTITIES):
    """{quantity: what} of the quantities that the sentence may speak of: the words of the sentence against the words of each quantity and its value texts"""
    words = _stems(sentence); extra = set()
    for w in re.findall(r"[a-z]+", sentence.lower()):
        extra |= _stems(SYN.get(w, ""))
    by = {}
    for v in values.values(): by.setdefault(v["q"], []).append(v)
    scored = []
    for q, vs in by.items():
        bag = _stems(q + " " + " ".join(v["what"] for v in vs))
        scored.append((len(bag & words) * 2 + len(bag & extra), q))
    scored.sort(key=lambda s: (-s[0], s[1]))
    return {q: by[q][0]["what"] or q for sc, q in scored[:n] if sc > 0} or {q: by[q][0]["what"] or q for _, q in scored[:5]}


def build_request(sentence, limits, rules, values):
    q = {}; opts = {}
    for i, lim in enumerate(limits):
        cand = candidates(sentence + " " + lim["text"], values); opts[i] = cand
        crit = {k: (w[:200] or k) for k, w in cand.items()}; crit["none"] = "None of the others: the limit measures something that no rule counts yet."
        q["m%d" % i] = {"type": "choice", "instructions": "A new design rule says: \"%s\". Its limit \"%s\" bounds one thing that other rules may also bound. Which of the listed things is it? Pick the thing whose number another rule could set against this one (for example the height of a button is the size of a target)." % (sentence, lim["text"]), "criteria": crit}
    for rid, r in rules.items():
        text = ("%s %s" % (r["rule"] or r["sentence"], ("Limit: %s." % r["limit"]) if r["limit"] else "")).strip()[:420]
        for k, ask in HOW_Q.items():
            q["%s__%s" % (rid, k)] = {"type": "noul", "instructions": "The other rule (%s): \"%s\" %s" % (rid, text, ask)}
    q["still"] = {"type": "noul", "instructions": "Can a still picture of one screen show whether this rule is followed? Say no when the rule is about speed, loading, motion over time, sound, what happens after a tap, or anything that a screenshot cannot hold."}
    return {"model": DECISION_MODEL, "input": "A new design rule: %s" % sentence, "questions": q}, opts


COMMON = set("every screen screens that this with have when from each their there other which where about shows show then than also does must should never always before after more less most only into over under same stand stands least most rule rules page pages user users person people used uses make makes keep keeps give gives take takes".split())


def _content(text): return {w[:5] for w in re.findall(r"[a-z]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", text).lower()) if len(w) > 3 and w not in COMMON}


def _words_of(text):
    w = _content(text)
    for x in re.findall(r"[a-z]+", text.lower()): w |= _content(SYN.get(x, ""))
    return w


def read_answers(reply, limits, opts, rules, values, sentence=""):
    if reply.get("error"): return [], [], reply["error"]
    ans = reply.get("answers") or {}; measures = []
    for i, lim in enumerate(limits):
        a = ans.get("m%d" % i) or {}; pr = a.get("probabilities") or {}
        if not pr: continue
        best = max(pr, key=pr.get)
        if best != "none" and best in opts[i] and pr[best] >= 0.3:
            if not lim.get("quantity"): lim["quantity"] = best
            measures.append({"limit": lim["id"], "quantity": best, "name": opts[i][best], "p": round(pr[best], 2)})
    near = []
    for rid, r in rules.items():
        ps = {k: (ans.get("%s__%s" % (rid, k)) or {}).get("noul") for k in HOW}
        ps = {k: v for k, v in ps.items() if isinstance(v, (int, float))}
        if not ps: continue
        k = next((x for x in ("a", "s") if ps.get(x, 0) >= NEAR_AT), "t" if ps.get("t", 0) >= TOUCH_AT else None)   # against and same outrank touches
        if k == "t" and not (_words_of(sentence) & _content(r["title"] + " " + r["rule"] + " " + r["subject_name"])): k = None   # a rule that shares no word with the draft is noise
        if k is None: continue
        near.append({"id": rid, "title": r["title"], "how": HOW[k], "p": round(ps[k], 2)})
    near.sort(key=lambda n: (n["how"] == "touches", -n["p"])); near = near[:MAX_NEAR]
    return measures, near, None


def read_still(reply):
    """{"p", "shows", "note"} from the first question of the request: can one still picture show the rule? None when the model did not answer."""
    a = ((reply or {}).get("answers") or {}).get("still") or {}
    if not isinstance(a.get("noul"), (int, float)): return None
    shows = a["noul"] >= 0.5
    return {"p": round(a["noul"], 2), "shows": shows, "note": "" if shows else "needs the running page"}


def _say(op, n, unit):
    f = " to ".join(str(x) for x in n); pre = {"≥": "at least ", "≤": "at most ", "=": "exactly ", "<": "under ", "≈": "about "}.get(op, "")
    return "%s%s%s" % (pre, f, (" " + unit) if unit else "")


def _rewrite(sentence, lims):
    for lim in sorted(lims, key=lambda l: -l["at"][0]): sentence = sentence[:lim["at"][0]] + "{%s}" % lim["id"] + sentence[lim["at"][1]:]
    return sentence


def _val(lim, **over):
    v = {"id": lim["id"], "op": lim["op"], "n": lim["n"], "unit": lim["unit"], "quantity": lim["quantity"], "scope": lim.get("scope") or "any"}
    if lim.get("refines"): v["refines"] = lim["refines"]
    v.update(over); return v


def _extra(lim, **over):
    e = {"q": lim["quantity"], "scope": lim.get("scope") or "any", "rel": lim["op"], "forms": [lim["n"]], "unit": lim["unit"], "refines": lim.get("refines")}
    e.update(over); return e


def _draft_with(first, sentence, lims, vals):
    d = dict(first); d["rule"] = _rewrite(sentence, lims); d["values"] = vals; return d


INF = 10 ** 9


def _interval(op, n):
    """the figures a limit allows, as (low, high); None for a limit that is no interval"""
    if op == "≥": return (n[0], INF)
    if op == "≤": return (-INF, n[0])
    if op == "<": return (-INF, n[0] - 1)
    if op == "=": return (n[0], n[0])
    if op == "range" and len(n) == 2: return (n[0], n[1])
    return None


def _compatible(mine, theirs):
    """both limits can hold at once: the figures they allow meet. None when one of them is no interval."""
    a, b = _interval(mine["op"], mine["n"]), _interval(theirs["op"], theirs["n"])
    if a is None or b is None: return None
    return max(a[0], b[0]) <= min(a[1], b[1])


def lean_line(root, first, sentence, limits, values, rules, changed=(), given=()):
    """The proof line. The clash check of the proof (Checks.lean `clash`) runs on each limit that has a known quantity. A clash that the proof reports
    stays in `clashes` only when the two limits cannot hold at once; two limits that can hold at once are told in `compatible`, with the word of the proof.
    The ways out (change every clashing rule, take the strictest limit, keep both as cases) are proved by the same check before they are offered.
    `given`: ids of the limits whose measure the draft itself carries (a person picked it): the save refuses every clash of such a value, so each hit stays a clash;
    only a measure that the model guessed is softened by `compatible`."""
    live = [l for l in limits if l.get("quantity") and l["quantity"] in {v["q"] for v in values.values()}]
    if not live: return {"ok": True, "clashes": []}
    hits = [[v for v in hs if v not in changed] for hs in quick.clashes(root, [_extra(l) for l in live])]   # values that the other drafts of the set change are no longer compared
    cards = []; compatible = []; tests = []; plan = []
    for lim, hs in zip(live, hits):
        if not hs: continue
        theirs = [values[v] for v in hs]
        mine_view = {"op": lim["op"], "n": lim["n"]}
        bad = list(theirs) if lim["id"] in given else [t for t in theirs if _compatible(mine_view, {"op": t["op"], "n": t["forms"][0] if t["forms"] else []}) is not True]
        fine = [t for t in theirs if t not in bad]
        for t in fine:
            compatible.append({"rule": t["rules"][0] if t["rules"] else "?", "value": t["id"], "mine": lim["id"], "theirs": {"op": t["op"], "n": t["forms"][0], "unit": t["unit"]}})
        if not bad: continue
        rules_hit = []
        for t in theirs:
            for r in t["rules"][:1] or ["?"]:
                if r not in rules_hit: rules_hit.append(r)
        plan.append((lim, theirs, bad, rules_hit))
        same_op = [t for t in theirs if t["rel"] in ("atLeast", "atMost") and t["forms"]]
        strict = None
        if same_op:
            first_rel = same_op[0]["rel"]; pool = [t for t in same_op if t["rel"] == first_rel]
            strict = (max if first_rel == "atLeast" else min)(pool, key=lambda t: t["forms"][0][0])
        tests += [_extra(lim, exclude=[t["id"] for t in theirs])]                                                     # theirs: all of them become this limit
        tests += [_extra(lim, rel=strict["rel"], forms=strict["forms"], unit=strict["unit"] or lim["unit"], refines=strict["id"])] if strict else [None]   # mine: the strictest of them
        tests += [_extra(lim, refines=(bad[0])["id"])]                                                                 # case: a named exception of theirs
    scope_tests = [(lim["id"], sc, _extra(lim, scope=sc)) for lim, _, bad, _ in plan for sc in ("phone", "appScreen", "page") if (lim.get("scope") or "any") == "any"]
    proved = quick.clashes(root, [t for t in tests if t] + [x[2] for x in scope_tests]) if any(tests) else []
    scope_ok = {}
    for (lid, sc, _), hit in zip(scope_tests, proved[len([t for t in tests if t]):]):
        if not hit: scope_ok.setdefault(lid, set()).add(sc)
    it = iter(proved)
    for lim, theirs, bad, rules_hit in plan:
        ok_theirs = not next(it)
        same_op = [t for t in theirs if t["rel"] in ("atLeast", "atMost") and t["forms"]]
        ok_mine = False; strict = None
        if same_op:
            first_rel = same_op[0]["rel"]; pool = [t for t in same_op if t["rel"] == first_rel]
            strict = (max if first_rel == "atLeast" else min)(pool, key=lambda t: t["forms"][0][0]); ok_mine = not next(it)
        ok_case = not next(it)
        mine = {k: lim[k] for k in ("id", "op", "n", "unit", "quantity", "scope")}; rep = strict or bad[0]
        theirs_card = {"id": rep["id"], "op": rep["op"], "n": rep["forms"][0] if rep["forms"] else [], "unit": rep["unit"], "quantity": rep["q"], "scope": rep["scope"], "rules": rep["rules"],
                       "also": [t["id"] for t in theirs if t["id"] != rep["id"]]}
        names = ", ".join(rules_hit); ways = []; settles = list(rules_hit)
        if ok_theirs:
            per = {}
            for t in theirs:
                if t["rules"]: per.setdefault(t["rules"][0], []).append({"id": t["id"], "op": lim["op"], "n": lim["n"], "unit": lim["unit"], "quantity": t["q"], "scope": t["scope"]})
            fig = _say(lim["op"], lim["n"], lim["unit"])
            label = ("Change %d rules to %s" % (len(per), fig)) if len(per) > 1 else ("Change %s to %s" % (names or "the other rule", fig))
            ways.append({"key": "theirs", "label": label[:45], "settles": settles, "note": "Every value of this quantity in %s is set to %s, and this rule keeps its limit. All are proved together." % (names, fig),
                         "drafts": [_draft_with(first, sentence, [lim], [_val(lim)])] + [{"id": r, "values": vs} for r, vs in per.items()]})
        if ok_mine and strict:
            u = strict["unit"] or lim["unit"]; fig = _say(strict["op"], strict["forms"][0], u)
            ways.append({"key": "mine", "label": ("Make this rule %s" % fig)[:45], "settles": settles, "note": "This rule takes the strictest limit of the others (%s) and keeps the rest as it is." % fig,
                         "drafts": [_draft_with(first, sentence, [lim], [_val(lim, op=strict["op"], n=strict["forms"][0], unit=u, refines=strict["id"])])]})
        if ok_case:
            ways.append({"key": "case", "label": ("Only as an exception to %s" % (rules_hit[0] if rules_hit else "the other rule"))[:45], "settles": settles,
                         "note": "This limit is a named exception of the one in %s: both stay, each for its own case." % (rules_hit[0] if rules_hit else "the other rule"),
                         "drafts": [_draft_with(first, sentence, [lim], [_val(lim, refines=bad[0]["id"])])]})
        for sc, nm in (("phone", "Only on a phone"), ("appScreen", "Only on an app screen"), ("page", "Only on a web page")):
            if sc in scope_ok.get(lim["id"], ()):
                ways.append({"key": "case", "label": nm, "settles": settles, "note": "This limit speaks for %s only; the other limits keep the rest." % nm[8:],
                             "drafts": [_draft_with(first, sentence, [lim], [_val(lim, scope=sc)])]})
        extra = len(theirs) - 1
        cards.append({"rule": first.get("id") or "this rule", "with": rules_hit[0] if rules_hit else "?", "with_all": rules_hit, "mine": mine, "theirs": theirs_card, "ways": ways,
                      "why": "This says %s; %s says %s%s. Both set the %s, so both cannot hold." % (_say(lim["op"], lim["n"], lim["unit"]), rules_hit[0] if rules_hit else "?", _say(rep["op"], theirs_card["n"], rep["unit"] or lim["unit"]),
                                                                                                          (" (and %d more limits in %s)" % (extra, names)) if extra else "", re.sub(r"([A-Z])", lambda m: " " + m.group(1).lower(), rep["q"]))})
    out = {"ok": not cards, "clashes": cards}
    if compatible: out["compatible"] = compatible
    return out


def draft(drafts, emit, cancelled=lambda: False, *, root=None):
    """Sends the five lines through emit as soon as each is known. Returns the lines as a dict (for tests)."""
    t0 = time.time(); root = read.repo(root); out = {}
    drafts = drafts if isinstance(drafts, list) else (drafts.get("drafts") if isinstance(drafts, dict) and "drafts" in drafts else [drafts])
    first = drafts[0] if drafts else {}; sentence = (first.get("rule") or "").strip()

    def send(key, value):
        out[key] = value; out["at_" + key] = round(time.time() - t0, 2)
        if not cancelled(): emit({key: value})
    values = read.values(root); rules = {k: v for k, v in read._load(root)[0].items() if k != first.get("id")}
    limits = L.read_limits(sentence, taken=values.keys())
    own = {v["id"]: v for v in (first.get("values") or []) if isinstance(v, dict) and v.get("id")}
    given = set()
    for lim in limits:      # a draft that carries a value with the id of a parsed limit: its scope, refines, quantity and figure win; only the place in the text comes from the parse
        v = own.get(lim["id"])
        if v:
            for k in ("op", "n", "unit", "quantity", "scope", "refines"):
                if v.get(k) not in (None, ""): lim[k] = v[k]
            if v.get("quantity"): given.add(lim["id"])
    send("limits", [dict(l) for l in limits])
    if cancelled() or not sentence: return out
    box = {}
    warm = threading.Thread(target=lambda: quick.warm_lean(root), daemon=True); warm.start()

    def ask():
        body, opts = build_request(sentence, limits, rules, values); box["opts"] = opts; box["reply"], _ = _post(body)
    asker = threading.Thread(target=ask, daemon=True); asker.start(); asker.join()
    if cancelled(): return out
    measures, near, err = read_answers(box.get("reply") or {}, limits, box.get("opts") or {}, rules, values, sentence)
    send("measures", measures)
    if err: out["error"] = err
    send("near", near)
    still = read_still(box.get("reply"))
    if still: send("still", still)
    if cancelled(): return out
    warm.join()
    try: lean = lean_line(root, first, sentence, limits, values, rules, {v.get("id") for d in drafts[1:] for v in (d.get("values") or [])}, given)
    except Exception as e: lean = {"ok": None, "clashes": [], "note": "The quick check could not run: %s" % str(e)[:200]}
    if not measures and limits and lean["ok"] is True and not any(l.get("quantity") for l in limits): lean = {"ok": None, "clashes": [], "note": "No limit could be matched to a known quantity, so nothing was compared."}
    send("lean", lean)
    out["done"] = {"seconds": round(time.time() - t0, 2)}
    if not cancelled(): emit({"done": out["done"]})
    return out
