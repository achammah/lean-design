"""Questions and calculations for the subject "Empty states and onboarding" (contract: studio/DECIDE.md).
Helpers come from colour.py. Code measures; the decision model gives every verdict."""
import re

from .colour import Q, add_text, BUTTONS, area, children_of, entry, fact, lim, measured, not_still, of, q, within

PICTURES = ("icon", "illustration", "image")
CHROME = ("filter-bar", "search-field", "search", "tabs", "tab", "select", "pagination")


def sentences(text):
    return [x for x in re.split(r"(?<=[.!?])\s+", text.strip()) if x]


def facts_empty_1(s):
    rid = "EMPTY-1"
    out = []
    for es in of(s, "empty-state")[:1]:
        inside = children_of(s, es)
        pics = [c for c in inside if c.kind in PICTURES]
        btn = [c for c in inside if c.kind in BUTTONS]
        words = [c for c in inside if c.text and c.kind not in BUTTONS]
        out.append(fact("Pictures in the empty view: %d; lines of words: %d" % (len(pics), len(words)), at=[] if pics else [es.id], prop="icon", now=len(pics)))
        out.append(measured("Buttons in the empty view", len(btn), "==", None, "", [] if btn else [es.id], "count", tol=0))
        dead = []
        for c in of(s, *CHROME):
            if c is es or c.id.startswith(es.id + ".") or es.id.startswith(c.id + "."):
                continue
            above = c.box[3] <= es.box[1] + 2 and es.box[1] - c.box[3] <= 200 and c.box[0] < es.box[2] and c.box[2] > es.box[0]
            if above or (c.parent and c.parent == es.parent):
                dead.append(c.id)
        out.append(fact("Filters, search or tabs standing over the empty body: %d" % len(dead), at=dead, prop="remove", now=len(dead)))
    return out


def facts_empty_2(s):
    rid = "EMPTY-2"
    out = []
    hints = [e for e in of(s, "hint", "help", "tooltip", "callout") if e.text]
    if hints:
        longest = max(hints, key=lambda e: len(sentences(e.text)))
        out.append(measured("Most sentences in one hint", len(sentences(longest.text)), "<=", lim(rid, "emptyInstructionSentencesMax"), "", [longest.id] if len(sentences(longest.text)) > (lim(rid, "emptyInstructionSentencesMax") or 99) else [], "words", tol=0))
    controls = of(s, "input", "textarea", "select", "switch", "slider")
    if controls:
        helped = [c.id for c in controls if [h for h in hints if h.parent == c.parent and c.parent]]
        out.append(fact("Controls with a hint beside: %d of %d" % (len(helped), len(controls)), at=[c.id for c in controls if c.id not in helped], prop="add", now=len(helped)))
    steps = of(s, "stepper")
    if steps:
        out.append(fact("Steppers or tours on the screen: %d" % len(steps), at=[e.id for e in steps], prop="add", now=len(steps)))
    return out


def facts_empty_5(s):
    out = []
    for d in of(s, "dialog", "popover")[:1]:
        inside = children_of(s, d)
        words = sum(len(c.text.split()) for c in inside if c.text and c.kind not in BUTTONS)
        btn = [c for c in inside if c.kind in BUTTONS]
        out.append(fact("Words of explanation: %d; buttons: %d" % (words, len(btn)), at=[d.id], prop="words", now=words))
    return out


RULES = {
    "EMPTY-1": entry("still", ("empty-state",), [
        q("parts", "Does the empty view show a picture or icon, a clear line and one main action?",
          "A friendly picture, one line about what to do and one prominent button.",
          "A bare line such as no items found, with no picture and no button."),
        q("chrome", "Are filters, sort, search and tabs hidden while there is nothing to act on?",
          "Only the empty view stands where the content will be.",
          "A full filter bar or search box sits over the empty body."),
        q("kind", "Does the copy say which kind of empty this is, and give the one act that fits it?",
          "First use, cleared, no results, no permission or error: the text says which, with the fitting act.",
          "The copy fits another kind, such as the first use picture for a search with no hits.")],
        facts_empty_1, "Give the empty view {at} a picture, one line and one action", "Empty views guide the next act"),
    "EMPTY-2": entry("still", (), [
        q("inflow", "Is there a short hint beside each control that needs one?",
          "Guidance stands beside the control that needs it, in one short sentence.",
          "A control that needs one has no hint, or the hint is long."),
        q("skip", "Where a tour step is shown, does it offer a way to skip?",
          "Each step shows a Skip button.",
          "A tour step has no Skip.")],
        facts_empty_2, "Put a short hint beside {at}", "Help lives in the flow"),
    "EMPTY-3": not_still("needs the whole flow in order", "Open the flow on a familiar example", "A familiar way into complexity"),
    "EMPTY-4": not_still("needs several steps of the flow", "Give the flow its setting, plot and mood", "Flows borrow story structure"),
    "EMPTY-5": entry("still", ("dialog", "popover"), [
        q("why", "If this asks for a right of the system, such as camera, place or notices, does one sentence say what the person gains, before the question?",
          "One sentence on what it is for, then the question.",
          "The question comes bare, with no word on what it is for.")],
        facts_empty_5, "Say in one sentence what {at} is for before asking", "A right is asked at the moment of need"),
}


TEXT = {
    "EMPTY-1": {"say": "An empty list shows a picture, one clear line and one button, with no filters.", "qs": {
        "parts": Q("Give the empty view a next step", "The empty view {at} has {now} buttons and no clear next step.", "The empty view is a bare line, with no picture or button.",
                   "On {at}: add a small picture, one friendly line and one button for the first item.",
                   "Picture, line and one button", "A bare No items leaves people at a dead end.", "Buttons in the empty view"),
        "chrome": Q("Hide the filters on an empty list", "These filters, search boxes or tabs stand over the empty body: {at}.", "Filters or a search box stand over an empty body.",
                    "Hide {at} until there is something to filter.",
                    "Only the empty view shows", "Controls with nothing to act on look broken.", "Filters, search"),
        "kind": Q("Say which kind of empty it is", "The text does not match why the view is empty.", "The text does not match why the view is empty.",
                  "Write the line for the reason: first use, nothing found, no access or an error. Add one fitting button.",
                  "Text and button fit the reason", "A wrong message, such as Create your first invoice after a search, misleads.")}},
    "EMPTY-2": {"say": "Help sits beside the control as one short sentence, and a tour can be skipped.", "qs": {
        "inflow": Q("Put the help beside the control", "The only help lives on another page, or the hint is long.", "The only help lives on another page, or the hint is long.",
                    "Add one short hint with an example beside the control that needs it.",
                    "A short hint beside each control", "Nobody leaves the screen to read a help page.", ""),
        "skip": Q("Let people skip the tour", "A tour shows steps with no way to skip or replay it.", "A tour shows steps with no way to skip or replay it.",
                  "Add a Skip button on each step, and a Replay tour link in Help.",
                  "Skip on every step", "A tour that cannot be skipped blocks people who want to start working.")}},
    "EMPTY-5": {"say": "A permission is asked only after one sentence that says why.", "qs": {
        "why": Q("Say why before asking", "The dialog {at} gives {now} words of explanation before the question.", "The question comes bare, with no word on what it is for.",
                 "On {at}: add one sentence above the question that says what the person gains.",
                 "One sentence of why, then the question", "A bare request makes people refuse out of caution.", "Words of explanation")}},
}
add_text(RULES, TEXT)

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'EMPTY-3': 'A complex task starts from a familiar example the person can look at and change.',
    'EMPTY-4': 'Each step of a flow follows from the last and says why it comes next.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('EMPTY-1', 'kind'), ('EMPTY-2', 'inflow'), ('EMPTY-2', 'skip')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
