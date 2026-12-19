"""One verdict on every rule, from Decision 2 (all rules in one call), corrected by the counted faults.

Decision 2 answers each rule with three probabilities: follows, breaks, not_visible. The verdict:
  not_visible  the picture does not show it:   P(not_visible) >= 0.6
  unsure       the picture may show it:        0.35 <= P(not_visible) < 0.6
  otherwise    share = P(breaks) / (P(breaks) + P(follows))
               broken  share >= 0.7   ·   partly  0.4 <= share < 0.7   ·   kept  share < 0.4
The probability of the verdict is P(breaks) for broken, P(follows) for kept, the larger of the two for partly,
and P(not_visible) for the two others."""
from . import data

NOT_VISIBLE_AT = 0.6
UNSURE_AT = 0.35
BROKEN_AT = 0.7
PARTLY_AT = 0.4
COUNTED_P = 0.95          # a fault that plain code counted


def classify(probabilities):
    follows = probabilities.get("follows", 0.0)
    breaks = probabilities.get("breaks", 0.0)
    hidden = probabilities.get("not_visible", 0.0)
    if hidden >= NOT_VISIBLE_AT:
        return "not_visible", hidden
    if hidden >= UNSURE_AT:
        return "unsure", hidden
    share = breaks / max(breaks + follows, 1e-9)
    if share >= BROKEN_AT:
        return "broken", breaks
    if share >= PARTLY_AT:
        return "partly", max(breaks, follows)
    return "kept", follows


def ask_rules(decider, picture):
    """{rule id: (verdict, p, probabilities)} for every rule of the library."""
    questions = {"rule__" + i: data.rule_question(i) for i in data.rules()}
    answers = decider.ask(picture, questions)
    out = {}
    for rule_id in data.rules():
        answer = answers.get("rule__" + rule_id)
        if answer:
            verdict, p = classify(answer["probabilities"])
            out[rule_id] = (verdict, round(p, 3), answer["probabilities"])
    return out


def apply_counted(verdicts, counted):
    """The plain code counts words and figures, so it outranks the model on its own rules.
    A counted fault makes its rule `broken`; a counted good point makes a broken or partly rule `kept`."""
    for finding in counted:
        rule_id = finding["rule"]
        if rule_id not in data.rules():
            continue
        if finding["kind"] == "fault":
            verdicts[rule_id] = ("broken", COUNTED_P, {})
        elif verdicts.get(rule_id, ("", 0, {}))[0] in ("broken", "partly"):
            verdicts[rule_id] = ("kept", COUNTED_P, {})
    return verdicts
