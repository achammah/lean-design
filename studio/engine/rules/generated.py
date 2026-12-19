"""Subject: assistant and generated content (GEN-1 to GEN-3). Scrolling behaviour of a running answer is not a still picture."""
import re

from .data_money import Q, entry, fact, far, ids

VAGUE = {"ok", "okay", "yes", "no", "confirm", "approve", "continue", "accept", "submit", "done", "allow"}
CLAIM = re.compile(r"\d[\d.,/:-]*")
MARKS = ("badge", "tag", "link", "icon", "icon-button", "count")
MODEL = re.compile(r"\b(ai|assistant|model|generated|written by)\b", re.I)
NOMATCH = re.compile(r"not in the (document|source|text)|no match|not found in", re.I)


def _texts(s, m):
    return [e for e in s.inside(m.id) if e.text.strip() and e.kind not in MARKS and e.kind not in ("button", "button-primary")]


# ================================================================ GEN-1
def facts_gen_1(s):
    out = []
    for m in s.of("message", "conversation", "text-block"):
        if m.kind == "conversation" and s.of("message"):
            continue
        body = _texts(s, m)
        claims = [e for e in body if CLAIM.search(e.text)]
        n = sum(len(CLAIM.findall(e.text)) for e in claims)
        marks = [e for e in s.inside(m.id) if e.kind in MARKS]
        said = [e for e in s.inside(m.id) if MODEL.search(e.text)]
        out.append(fact("%d figures or dates in the text, %d source marks" % (n, len(marks)), "a source mark for each claim", len(marks) >= n, ids(claims), "add", len(marks), (n, None), "marks"))
        out.append(fact("%d lines say that a model wrote the text" % len(said), "one quiet line", bool(said), ids(said or [m]), "add", len(said), ("note",)))
        gaps = [e for e in s.inside(m.id) if NOMATCH.search(e.text)]
        out.append(fact("%d fields say they are not in the document" % len(gaps), "", None, ids(gaps), "words", len(gaps)))
        break
    return out


# ================================================================ GEN-3
def _acts(s):
    out = []
    for m in s.of("card", "dialog", "alert", "message", "list-item"):
        b = [e for e in s.inside(m.id) if e.kind in ("button", "button-primary") and e.text.strip()]
        waits = any(re.search(r"waiting|approv|proposed|assistant|\?", e.text, re.I) for e in s.inside(m.id) if e.text)
        if b and (len(b) >= 2 or waits or m.kind == "message"):  # a card with one plain button is no act that waits
            out.append((m, b))
    return out


def facts_gen_3(s):
    out = []
    acts = _acts(s)
    for m, b in acts[:1]:
        words = sum(len(e.text.split()) for e in _texts(s, m))
        figs = [e for e in _texts(s, m) if re.search(r"\d", e.text)]
        out.append(fact("%d buttons in the card, %d words and %d lines with a figure" % (len(b), words, len(figs)), "both answers in the card", len(b) >= 2, ids(b), "add", len(b), (2, None), "buttons"))
        vague = [e for e in b if e.text.strip().lower() in VAGUE]
        out.append(fact("%d of %d buttons name no act or object" % (len(vague), len(b)), "the button names the act and its object", not vague, ids(vague or b), "words", len(vague), (None, 0)))
        row = m.kind == "list-item" or (m.like and sum(1 for e in s.elements if e.like == m.like) >= 3)
        out.append(fact("The waiting act stands %s" % ("as one line among others" if row else "in a card of its own"), "a card apart from the finished steps", not row, [m.id], "kind", "line" if row else "card", ("card",)))
    return out


RULES = {
    "GEN-1": entry(("message", "conversation", "text-block"), [
        Q("source", "Does each figure, name or date that a model wrote carry a mark that opens its source?",
          "Each claim ends with a small chip or link to its source.", "Figures and dates stand with no way to see where they come from.",
          name="Add a source mark to each claim", now="Lines with figures or dates and no source mark: {at}.", now0="Figures and dates have no source mark.",
          do="On {at}: add a small chip after each figure that opens its source.", done="Each claim ends with a source chip",
          why="Readers cannot check a fluent claim without searching."),
        Q("said", "Where a reader could take the text for a person's work, does a short line say that a model wrote it?",
          "A short line says the text was written by a model.", "Nothing says that a model wrote it.",
          name="Say that a model wrote it", now="No line says that a model wrote the text {at}.", now0="No line says that a model wrote the text.",
          do="On {at}: add one short line such as 'Written by an assistant'.", done="A short line says a model wrote it",
          why="Readers take generated text for the work of a person."),
        Q("none", "Where a value is missing, does the field say so in words, with no guess?",
          "Missing values say 'not in the document'.", "A missing value shows a guess.",
          name="Say 'not in the document'", now="A value with no match in {at} shows a guess.", now0="A missing value shows a guess.",
          do="On {at}: write 'not in the document' instead of a guess.", done="Missing values say so in words",
          why="A guess looks like a fact.")], facts_gen_1,
        "Add a source mark to each claim of {at}", "Each claim opens its source",
        say="Every generated fact ends with a mark that opens its source.", tags={'source marks': 'source', 'model wrote': 'said', 'not in the document': 'none'}),
    "GEN-2": far("needs scrolling during a running answer", "Let go at the first scroll up", "A running answer never moves the reader"),
    "GEN-3": entry(("card", "dialog", "alert", "message", "list-item"), [
        Q("whole", "Does the card alone tell what will happen, to whom, how much and from where?",
          "The card states the act, its object, its size and its source, and holds both answers.", "Details are missing or behind a link, so the yes is given blind.",
          name="Put the whole act in one card", now="The card {at} leaves out the object, the size or the source.", now0="Details of the act are missing or behind a link.",
          do="On {at}: write the act, who it affects, how much and from where, in the card.", done="One card tells the whole act",
          why="A yes given without the facts is a blind yes."),
        Q("button", "Does the button name the act and its object (not 'OK' or 'Yes')?",
          "The button reads like 'Send at nine' or 'Pay 120 EUR'.", "The button says only 'OK', 'Yes' or 'Approve'.",
          name="Name the act on the button", now="Buttons that say only OK or Yes: {at}.", now0="The button says only OK or Yes.",
          do="On {at}: write the act and its object on the button, such as 'Send at nine'.", done="The button names the act",
          why="A button that says OK hides what happens."),
        Q("apart", "Does the waiting act stand in a card of its own, apart from the steps that already ran?",
          "The act waits in its own card.", "The waiting act is one more line in a log of finished steps.",
          name="Give the waiting act its own card", now="The waiting act {at} is one line among finished steps.", now0="The waiting act is one line among finished steps.",
          do="On {at}: draw the act as a card apart from the list of finished steps.", done="The waiting act has a card of its own",
          why="Buried in a log, the act is approved without being seen.")], facts_gen_3,
        "Give the waiting act of {at} its own card", "An act waits in one clear card",
        say="A waiting act sits in its own card with all the facts and both answers.", tags={'buttons in the card': 'whole', 'name no act': 'button', 'waiting act': 'apart'}),
}

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'GEN-2': 'A growing answer stops following the reader at the first scroll up, with a Newest button.',
}.items():
    RULES[_id]["say"] = _say
