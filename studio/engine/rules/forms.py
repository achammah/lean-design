"""Questions and calculations for the subject "Forms and controls" (contract: studio/DECIDE.md).
Helpers come from colour.py. Code measures; the decision model gives every verdict."""
import re

from .actions import ON
from .colour import Q, add_text, BUTTONS, CHECKS, INPUTS, area, children_of, entry, fact, lim, measured, not_still, of, overlap, q, texts, within
from .overlays import facts_dlg_4

FIELDS = ("input", "textarea", "select", "search")


def labels_near(s, f, reach=48):
    """Labels of a field: same parent, above it or on its left, not farther than `reach` px."""
    out = []
    for l in of(s, "label"):
        if not l.text or l.parent != f.parent:
            continue
        above = l.box[3] <= f.box[1] + 2 and f.box[1] - l.box[3] <= reach and l.box[0] < f.box[2] and l.box[2] > f.box[0]
        left = l.box[2] <= f.box[0] + 2 and f.box[0] - l.box[2] <= reach and l.box[1] < f.box[3] and l.box[3] > f.box[1]
        if above or left:
            out.append(l)
    return out


def rows_of_boxes(s):
    """Rows of three or more equal boxes with the same top: the way a code is split into one box for each sign."""
    out = []
    pool = [e for e in of(s, *FIELDS) if e.w <= 1.6 * e.h]
    done = set()
    for e in pool:
        if e.id in done:
            continue
        row = [o for o in pool if abs(o.box[1] - e.box[1]) <= 2 and abs(o.w - e.w) <= 2]
        if len(row) >= 3:
            out.append(row)
            done |= {o.id for o in row}
    return out


# ---------- FORM-1 -------------------------------------------------------------------------------------------

def facts_form_1(s):
    fields = of(s, *FIELDS, *CHECKS)
    if not fields:
        return []
    out = [fact("Fields in the form: %d" % len(fields), prop="count", now=len(fields))]
    seen, dup = {}, []
    for l in of(s, "label"):
        t = re.sub(r"[\s*:]+$", "", l.text.strip().lower())
        if t:
            seen.setdefault(t, []).append(l)
    dup = [l for v in seen.values() if len(v) > 1 for l in v]
    out.append(fact("Labels that appear more than once: %d" % len({l.text.strip().lower() for l in dup}), at=[l.id for l in dup], prop="remove", now=len(dup)))
    return out


# ---------- FORM-2 -------------------------------------------------------------------------------------------

def facts_form_2(s):
    rows = rows_of_boxes(s)
    out = []
    fields = of(s, *FIELDS)
    if rows:
        big = max(rows, key=len)
        out.append(fact("Rows of one-sign boxes: %d, the longest of %d" % (len(rows), len(big)), at=[e.id for e in big], prop="count", now=len(rows)))
    wide = [e for e in fields if e.w > 1.6 * e.h]
    if fields:
        out.append(fact("Single free boxes: %d" % len(wide), prop="count", now=len(wide)))
    return out


# ---------- FORM-3 -------------------------------------------------------------------------------------------

def facts_form_3(s):
    errs = [e for e in of(s, "error") if e.text]
    if not errs:
        return []
    short = sorted(errs, key=lambda e: len(e.text.split()))
    return [fact("Error messages: %d, the shortest has %d words" % (len(errs), len(short[0].text.split())), at=[short[0].id], prop="words", now=len(short[0].text.split()))]


# ---------- FORM-4 -------------------------------------------------------------------------------------------

def facts_form_4(s):
    rid = "FORM-4"
    fields = of(s, *FIELDS)
    if not fields:
        return []
    out = []
    diffs = []
    for f in fields:
        labs = labels_near(s, f)
        hints = [h for h in of(s, "hint", "help") if h.parent == f.parent and h.ink and h.text]
        if labs and hints and labs[0].ink:
            diffs.append(((labs[0].ink.size - hints[0].ink.size) * 0.75, f.id))
    if diffs:
        diffs.sort()
        out.append(measured("Hint is smaller than its label by", round(diffs[0][0], 1), ">=", lim(rid, "formHintSizeGap"), "pt",
                            [i for d, i in diffs if lim(rid, "formHintSizeGap") is not None and d < lim(rid, "formHintSizeGap") - 0.5], "size", tol=0.5))
    alone = [f.id for f in fields if f.kind != "search" and not labels_near(s, f)]
    out.append(fact("Fields with no label beside them: %d of %d" % (len(alone), len(fields)), at=alone, prop="add", now=len(alone)))
    inside = [h.id for h in of(s, "hint", "help") if any(within(h.box, f.box, 1) for f in fields)]
    if inside:
        out.append(fact("Hints drawn inside the box: %d" % len(inside), at=inside, prop="place", now=len(inside)))
    return out


# ---------- FORM-5 -------------------------------------------------------------------------------------------

def facts_form_5(s):
    pool = of(s, "switch", "checkbox")
    if not pool:
        return []
    on = [e for e in pool if e.state in ON]
    return [fact("Switches and boxes already on at rest: %d of %d" % (len(on), len(pool)), at=[e.id for e in on], prop="state", now=len(on))]


# ---------- FORM-6 -------------------------------------------------------------------------------------------

def facts_form_6(s):
    fields = of(s, "input")
    if not fields:
        return []
    fed = []
    for f in fields:
        for m in of(s, "progress-bar", "list", "stepper"):
            if m.box[1] >= f.box[3] - 2 and m.box[1] - f.box[3] <= 80 and m.box[0] < f.box[2] and m.box[2] > f.box[0]:
                fed.append(f.id)
                break
    bare = [f.id for f in fields if f.id not in fed]
    return [fact("Fields with a meter or checklist under them: %d of %d" % (len(fed), len(fields)), at=bare, prop="add", now=len(fed))]


# ---------- FORM-7 -------------------------------------------------------------------------------------------

def is_round(e):
    return e.radius is not None and e.radius >= min(e.w, e.h) / 2 - 1


def facts_form_7(s):
    out = []
    ctl = [e for e in of(s, "checkbox", "radio") if e.radius is not None]
    wrong = [e for e in ctl if (e.kind == "radio") != is_round(e)]
    if ctl:
        out.append(fact("Radios drawn square or boxes drawn round: %d of %d" % (len(wrong), len(ctl)), at=[e.id for e in wrong], prop="radius", now=len(wrong)))
    labs = [l for l in of(s, "label") if l.text]
    star = [l for l in labs if "*" in l.text]
    note = [l for l in labs if re.search(r"\([^)]*\)\s*$", l.text)]
    if labs:
        ways = (1 if star else 0) + (1 if note else 0)
        out.append(measured("Ways of marking required or optional", ways, "<=", None, "", [l.id for l in star + note] if ways > 1 else [], "words", tol=0))
        out.append(fact("Labels with a star: %d; with a note in brackets: %d; of %d" % (len(star), len(note), len(labs)), at=[l.id for l in star + note], prop="words", now=len(star) + len(note)))
    return out


# ---------- FORM-8 -------------------------------------------------------------------------------------------

def facts_form_8(s):
    out = []
    sets = {}
    for r in of(s, "radio"):
        sets.setdefault(r.parent, []).append(r)
    most = lim("FORM-8", "formTierPickerOptionsMax")
    plain = [v for v in sets.values() if 2 <= len(v) <= (most or 5)
             and len({round(m.box[0]) for m in v}) == 1 and not [p for p in of(s, "card") if any(within(m.box, p.box, 2) for m in v)]]
    if sets:
        out.append(fact("Bare stacks of up to a few radios with no card: %d" % len(plain), at=[m.id for v in plain for m in v], prop="kind", now=len(plain)))
    return out + facts_dlg_4(s)


# ---------- FORM-12 ------------------------------------------------------------------------------------------

def facts_form_12(s):
    rid = "FORM-12"
    fields = of(s, *FIELDS)
    out = []
    if s.device in ("phone", "tablet"):
        sizes = []
        for f in fields:
            t = f.ink if f.ink and f.ink.size else None
            if t is None:
                kid = [c for c in children_of(s, f) if c.ink and c.ink.size]
                t = kid[0].ink if kid else None
            if t:
                sizes.append((t.size, f.id))
        if sizes:
            sizes.sort()
            out.append(measured("Smallest text in a field", sizes[0][0], ">=", lim(rid, "formTouchFieldText"), "px",
                            [i for v, i in sizes if lim(rid, "formTouchFieldText") is not None and v < lim(rid, "formTouchFieldText") - 1], "size"))
    narrow = lim(rid, "formOneColumnBelow")
    if narrow is not None and s.width < narrow and fields:
        cols = []
        for f in sorted(fields, key=lambda f: f.box[0]):
            if not cols or f.box[0] - cols[-1][0] > 8:
                cols.append([f.box[0], [f]])
            else:
                cols[-1][1].append(f)
        out.append(measured("Columns of fields", len(cols), "<=", 1 if narrow is not None else None, "", [f.id for c in cols for f in c[1]] if len(cols) > 1 else [], "place", tol=0))
    gaps = []
    for c in of(s, "checkbox", "radio"):
        labs = [l for l in of(s, "label", "body") if l.text and l.box[0] >= c.box[2] - 1 and abs((l.box[1] + l.box[3]) / 2 - (c.box[1] + c.box[3]) / 2) < max(c.h, l.h)]
        if labs:
            nearest = min(labs, key=lambda l: l.box[0] - c.box[2])
            gaps.append((nearest.box[0] - c.box[2], c.id))
    if gaps:
        gaps.sort(reverse=True)
        out.append(measured("Widest gap between a box and its label", round(gaps[0][0]), "<=", None, "px", [gaps[0][1]], "gap"))
    return out


# ---------- FORM-13 ------------------------------------------------------------------------------------------

def facts_form_13(s):
    btn = of(s, *BUTTONS)
    if not btn:
        return []
    off = [b for b in btn if b.state == "disabled"]
    return [fact("Buttons greyed out at rest: %d of %d" % (len(off), len(btn)), at=[b.id for b in off], prop="state", now=len(off))]


# ---------- FORM-14 ------------------------------------------------------------------------------------------

def facts_form_14(s):
    kb = of(s, "keyboard")
    if not kb:
        return []
    top = min(k.box[1] for k in kb)
    pool = of(s, *FIELDS, *BUTTONS, "error", "hint", "help", "label")
    under = [e for e in pool if e.box[3] > top + 1]
    return [fact("Room above the keyboard: %d px" % round(top), at=[], prop="height", now=round(top), unit="px"),
            fact("Fields, buttons and messages under the keyboard: %d" % len(under), at=[e.id for e in under], prop="place", now=len(under))]


# ---------- FORM-15 ------------------------------------------------------------------------------------------

def facts_form_15(s):
    fields = of(s, *FIELDS)
    if not fields:
        return []
    out = []
    rows = rows_of_boxes(s)
    if rows:
        out.append(fact("Rows of one-sign boxes: %d, the longest of %d" % (len(rows), len(max(rows, key=len))), at=[e.id for e in max(rows, key=len)], prop="count", now=len(rows)))
    shown = [f.id for f in fields if [b for b in of(s, "icon-button") if overlap(b.box, f.box) or (b.parent == f.parent and abs(b.box[1] - f.box[1]) < f.h)]]
    out.append(fact("Fields with a control inside their row: %d of %d" % (len(shown), len(fields)), at=[f.id for f in fields if f.id not in shown], prop="add", now=len(shown)))
    return out


# ---------- FORM-17 ------------------------------------------------------------------------------------------

def facts_form_17(s):
    comp = of(s, "composer")
    if not comp:
        return []
    c = comp[0]
    gap = round(s.height - c.box[3])
    out = [measured("Space under the writing field", gap, "<=", None, "px", [c.id], "place")]
    kids = sorted(children_of(s, c), key=lambda k: k.box[2])
    if kids:
        out.append(fact("Last part at the right end of the field: %s" % kids[-1].kind, at=[kids[-1].id], prop="place", now=kids[-1].kind))
    return out


RULES = {
    "FORM-1": entry("still", ("form",), [
        q("few", "Does each field have a clear reason to be asked, with nothing the system already knows asked twice?",
          "Only needed fields; data already given is prefilled or marked the same as before.",
          "Fields nobody uses, or a second blank block that repeats an address the person already gave.")],
        facts_form_1, "Drop the fields of {at} that nothing uses or that repeat", "Only the fields that are needed"),
    "FORM-2": entry("still", ("form", "field", "input"), [
        q("free", "Is each answer that varies between people, such as a name, a date or a phone number, one free field?",
          "Names, dates and phones are one forgiving field, echoed back in a clear form.",
          "A name is cut into rigid first, middle and last boxes, or a phone into forced parts."),
        q("split", "Is a short fixed code split into one box for each sign?",
          "A four sign code stands in four boxes that move on by themselves.",
          "A short fixed code is one free box.")],
        facts_form_2, "Make the fields of {at} one forgiving box or split boxes as fits", "Format fits how the data varies"),
    "FORM-3": entry("still", ("error",), [
        q("form", "Does each error message say what form is expected, rather than only calling the input wrong or invalid?",
          "The message names the expected form, for example the format of a phone number.",
          "The message only says invalid or wrong and blames the input.")],
        facts_form_3, "Say the expected form in the messages of {at}", "Errors say what is expected"),
    "FORM-4": entry("still", ("input", "textarea", "select", "search"), [
        q("hint", "Is each hint outside the box, under the label?",
          "The hint stands under the label, outside the box.",
          "The hint is inside the box at label size, so it reads as already filled."),
        q("label", "Does each field keep a label that stays after typing, with the placeholder only an example?",
          "A label stays beside or above the field; the placeholder shows an example value.",
          "A field is known only by its placeholder, which vanishes when typing, or the placeholder is an instruction.")],
        facts_form_4, "Give the fields of {at} a lasting label and a smaller hint outside", "Hints and labels survive typing"),
    "FORM-5": entry("still", ("switch", "checkbox"), [
        q("consent", "Are consent and sharing choices off until the person turns them on?",
          "Sharing is off and marketing is unchecked.",
          "Data sharing or marketing is already on.")],
        facts_form_5, "Switch {at} off until the person chooses", "Consequential choices start empty"),
    "FORM-6": entry("still", ("input",), [
        q("live", "Where a field has rules, such as a password, does a checklist or meter show which rule is met and which is not?",
          "A live list of rules or a graded bar names each rule as it is met.",
          "Nothing tells which rule is unmet until the form is sent.")],
        facts_form_6, "Add a live checklist of rules under {at}", "Rules show as the person types"),
    "FORM-7": entry("still", (), [
        q("shape", "Are pick-one choices round and independent choices square, never swapped for style?",
          "Radios are round and checkboxes are square.",
          "Radios are drawn square, or checkboxes are drawn round."),
        q("mark", "Is required or optional marked in one way, on the smaller set of fields?",
          "One convention, such as a note on the few optional fields, across the form.",
          "Stars on some fields and notes on others, or the larger set is marked.")],
        facts_form_7, "Draw the controls of {at} in their own shape and mark in one way", "Shapes and marks mean one thing"),
    "FORM-8": entry("still", ("popover", "menu", "radio"), [
        q("panel", "Is the opened picker as well ordered as a screen: grouped, one main action, not a cramped dump?",
          "A sectioned panel with a quiet action row.",
          "Equal weight buttons over an ungrouped pile of options."),
        q("cards", "Are a few plans or tiers shown as selectable cards, not a bare stack of radio circles?",
          "The tiers stand side by side as cards, the chosen one marked.",
          "Four plans are a vertical stack of radio circles with labels.")],
        facts_form_8, "Show the options of {at} as grouped cards or a sectioned panel", "Pickers are designed, not default"),
    "FORM-9": entry("still", (), [
        q("standard", "Is every control one that the standard components of the platform can produce, in the brand colour, with the learned shape?",
          "Each control is a known shape of the platform, styled to the brand.",
          "A control is drawn in a way no standard component gives, such as a date range as a dial.")],
        None, "Build the control from a standard component", "Controls are standard, styled"),
    "FORM-10": not_still("needs the same task done many times", "Offer record once, replay many for repeated tasks", "Repetition gets a macro"),
    "FORM-11": not_still("needs the localized screens", "Plan the control order for each language", "Sentence blanks planned per language"),
    "FORM-12": entry("still", ("input", "textarea", "select", "search", "checkbox", "radio"), [
        q("size", "On a touch screen, is the text in every field large enough that the phone does not zoom?",
          "Field text is at the size that keeps the page still.",
          "Field text is small, so the phone zooms in on focus."),
        q("column", "On a narrow screen is the form one column?",
          "Fields stand in a single column.",
          "Fields sit side by side on a narrow screen."),
        q("hit", "Is there no gap between each checkbox and its label?",
          "The box and its words are one target.",
          "A gap separates the box from its label.")],
        facts_form_12, "Set the field text of {at} to {want}", "Fields are easy to use on a phone"),
    "FORM-13": entry("still", (), [
        q("live", "Is the submit button live at rest, not greyed out to hint at invalid input?",
          "The send button is ready; problems are told after a press.",
          "The send button is greyed out until the form is valid.")],
        facts_form_13, "Make the button {at} live and tell problems after the press", "Submit stays live until pressed"),
    "FORM-14": entry("still", ("keyboard",), [
        q("view", "With the keyboard open, do the field in use, its message and the send act stay in view?",
          "The form moved up; the send act stands right above the keyboard.",
          "The last field or the send act lies under the keyboard.")],
        facts_form_14, "Move the form of {at} above the keyboard", "The open keyboard hides nothing"),
    "FORM-15": entry("still", ("input",), [
        q("code", "Does a sent code go into one field that takes a whole paste, not one box for each sign?",
          "One field takes the whole code.",
          "Six boxes take one typed digit each."),
        q("way", "Does the sign in offer another way in beside the password?",
          "A link, a key or an account stands beside the password.",
          "Only a password, with no other way in.")],
        facts_form_15, "Give the sign in {at} one code field and another way in", "Signing in needs no memory test"),
    "FORM-16": not_still("needs Enter pressed in fields", "Make Enter send one line fields and break lines in notes", "Enter does what the field expects"),
    "FORM-17": entry("still", ("composer",), [
        q("foot", "Does the writing field stand at the foot of the conversation, with its send act at its right end?",
          "The field touches the bottom edge and ends with the send act.",
          "The writing field stands at the top or in the middle of the conversation.")],
        facts_form_17, "Put the writing field {at} at the foot with send at its right", "The writing field is at the foot"),
}


TEXT = {
    "FORM-1": {"say": "A form asks only for what the product uses, and asks it once.", "qs": {
        "few": Q("Remove the repeated fields", "These labels appear twice in this form: {at}.", "Fields nobody uses, or repeated blocks, are in this form.",
                 "Remove the repeat in {at}, or add a same-as-above checkbox.",
                 "Each field asked once", "Every extra field costs you some of the people who start the form.", "Labels that appear")}},
    "FORM-2": {"say": "Names, dates and phones go in one forgiving box; short fixed codes get one box per sign.", "qs": {
        "free": Q("Use one box for the answer", "A name, date or phone is cut into rigid boxes.", "A name, date or phone is cut into rigid boxes.",
                  "Replace the boxes with one field that accepts any format, and show the result back.",
                  "One box for a name, date or phone", "Names and phones vary, and rigid boxes reject real people."),
        "split": Q("Split the code into boxes", "A short fixed code stands in one free box.", "A short fixed code is one free box, or a long number is one box.",
                   "Show one box for each sign of the code. Move to the next box by itself.",
                   "One box for each sign of the code", "Short boxes make typing errors easier to spot.")}},
    "FORM-3": {"say": "An error message says what to type, not only that the input is wrong.", "qs": {
        "form": Q("Say what is expected in the error", "The error {at} is only {now} words long.", "An error only says invalid or wrong.",
                  "Rewrite {at} to say what to type, for example: Enter 10 digits.",
                  "Errors say what to type", "Invalid blames the person and does not tell them how to fix it.", "Error messages")}},
    "FORM-4": {"say": "A hint sits under a smaller label, outside the box, and each field keeps its label.", "qs": {
        "hint": Q("Move the hint out of the box", "These hints sit inside the box: {at}.", "The hint is inside the box at label size, so it looks filled in.",
                  "Move {at} under the label, two points smaller than the label.",
                  "Hint below the label, smaller", "A hint inside the box looks typed, so people skip the field.", "Hints drawn inside"),
        "label": Q("Keep a label on each field", "These fields have no label beside them: {at}.", "A field is known only by its placeholder.",
                   "Add a label above {at}. Keep the placeholder as an example only.",
                   "Every field has a label", "Once people type, a placeholder vanishes and they forget the question.", "Fields with no label")}},
    "FORM-5": {"say": "Consent and sharing choices start off; only probable values are prefilled.", "qs": {
        "consent": Q("Switch the consent choices off", "These switches or boxes are already on: {at}.", "Sharing or marketing choices are already switched on.",
                     "Switch {at} off. Prefill only harmless values, such as a state from a ZIP code.",
                     "Consent choices start off", "A choice made for the person without asking can break their trust.", "Switches and boxes")}},
    "FORM-6": {"say": "A field with rules shows which rule is met as the person types.", "qs": {
        "live": Q("Show the rules live", "Nothing under the password field says which rule is met.", "Nothing says which rule is unmet until the form is sent.",
                  "Add a list of the rules under the field. Tick each rule as it is met.",
                  "A live list of rules", "People learn which rule failed only after sending, and must start over.", ""),}},
    "FORM-7": {"say": "Round buttons mean one choice; square boxes mean several. Required fields are marked one way.", "qs": {
        "shape": Q("Draw the right shape", "These controls have the wrong shape: {at}.", "Radios are drawn square, or checkboxes are drawn round.",
                   "Draw {at} round if only one can be chosen, and square if several can be ticked.",
                   "Round for one, square for several", "People expect the shape to say whether they can pick more than one.", "Radios drawn square"),
        "mark": Q("Mark required fields one way", "Fields are marked in {now} different ways: {at}.", "Stars on some fields, notes on others.",
                  "On {at}: pick one way, such as (optional), and use it everywhere.",
                  "One way of marking fields", "Mixed marks make people unsure which fields they can skip.", "Ways of marking")}},
    "FORM-8": {"say": "An opened picker is laid out with care, and plans show as cards, not radios.", "qs": {
        "panel": Q("Organise the picker panel", "{n} filled buttons stand in the picker: {at}.", "The opened picker is a plain pile of options.",
                   "On {at}: group the options under headings, and keep one filled button in the picker.",
                   "Grouped options, one filled button", "A plain pile of options is slow to scan.", "Solid buttons in the panel"),
        "cards": Q("Show the plans as cards", "These short sets of radios are bare stacks: {at}.", "Plans are a vertical stack of radio circles.",
                   "Show each option of {at} as a card, side by side. Mark the chosen card with a border and a check.",
                   "Options shown as cards", "Cards show what each plan includes and are easier to compare.", "Bare stacks")}},
    "FORM-9": {"say": "Every control is a standard one, styled to your brand.", "qs": {
        "standard": Q("Use a standard control", "A control is drawn in a way standard controls cannot do.", "A control is drawn in a way standard controls cannot do.",
                      "Rebuild it from a standard control, such as a two-field date picker, and style it.",
                      "Controls are standard ones", "Custom controls break keyboard use and surprise people.")}},
    "FORM-12": {"say": "Field text is large enough that a phone does not zoom, and a phone form has one column.", "qs": {
        "size": Q("Enlarge the text in the fields", "These fields use text smaller than {want} pixels, the smallest {now}: {at}.", "Field text is small, so the phone zooms in on focus.",
                  "Set the text of {at} to at least {want} pixels.",
                  "Field text at {want} pixels or more", "The phone zooms in when typing, and the page jumps.", "Smallest text"),
        "column": Q("Use one column", "The form has {now} columns on a narrow screen: {at}.", "Fields sit side by side on a narrow screen.",
                    "Stack the fields of {at} in one column.",
                    "One column of fields", "Side-by-side fields are cramped on a phone.", "Columns of fields"),
        "hit": Q("Close the gap to the label", "The box {at} stands {now} pixels from its label.", "A gap separates a box from its label.",
                 "On {at}: make the box and its label one pressable area, with no gap.",
                 "Box and label press as one", "A gap leaves dead space where a tap does nothing.", "Widest gap")}},
    "FORM-13": {"say": "The send button is live from the start; problems show after the press.", "qs": {
        "live": Q("Make the send button live", "These buttons are greyed out before any press: {at}.", "The send button is greyed out until the form is valid.",
                  "Enable {at} from the start. Show what is missing after the press.",
                  "The send button is always live", "A greyed button gives no clue to what is missing.", "Buttons greyed out")}},
    "FORM-14": {"say": "With the keyboard open, the field, its message and the send button stay in view.", "qs": {
        "view": Q("Keep the form above the keyboard", "These fields or buttons lie under the keyboard: {at}.", "The send button or the last field lies under the keyboard.",
                  "Scroll the form up when the keyboard opens, so {at} stand above it.",
                  "Everything needed stands above the keyboard", "People cannot see or press what the keyboard covers.", "Fields, buttons")}},
    "FORM-15": {"say": "A sent code goes into one field that takes a paste, and sign in has another way in.", "qs": {
        "code": Q("Use one field for the code", "The code is split into {n} boxes: {at}.", "The code needs one box for each sign.",
                  "Replace the boxes {at} with one field that takes a pasted code.",
                  "One field takes the whole code", "Boxes fight a pasted code and a password manager.", "Rows of one-sign"),
        "way": Q("Add a way in without a password", "The sign in has no show button on the password and no other way in.", "Only a password that cannot be shown, with no other way in.",
                 "Add a show button in the password field. Add a link such as Send me a link below it.",
                 "Show button and another way in", "Remembering and retyping a password locks out many people.", ""),}},
    "FORM-17": {"say": "The writing field stands at the foot of a conversation, with send at its right end.", "qs": {
        "foot": Q("Move the writing field to the foot", "The writing field {at} stands {now} pixels above the bottom edge.", "The writing field stands at the top or in the middle.",
                  "Move {at} to the bottom edge, with the send button at its right end.",
                  "Field at the foot, send on its right", "People expect to type where the newest message appears.", "Space under")}},
}
add_text(RULES, TEXT)

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'FORM-10': 'When people repeat the same steps on many items, they record them once and replay them.',
    'FORM-11': "A sentence with blanks follows each language's word order and is rebuilt for each language.",
    'FORM-16': 'In a one-line field Enter sends; in a multi-line box Enter starts a new line.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('FORM-2', 'free'), ('FORM-2', 'split'), ('FORM-6', 'live'), ('FORM-9', 'standard'), ('FORM-15', 'way')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
