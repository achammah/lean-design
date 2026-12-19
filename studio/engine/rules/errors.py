"""Subject: errors, reversibility and undo (ERR-1 to ERR-10). Only the still halves are asked: messages, dialogs, progress."""
import re

from .data_money import Q, colour_only_fact, entry, fact, far, hue_sat, ids, lim, lo

BLAME = re.compile(r"\b(you entered|you must|you failed|you did not|you didn't|your fault|invalid|illegal|incorrect|wrong input)\b", re.I)
GENERIC = re.compile(r"\boops\b|something went wrong|an error occurred|unknown error", re.I)
CODE_FIRST = re.compile(r"^\W*(error\s*)?[A-Z]{0,3}-?\d{3,}\b|^\W*\(?E-?\d+\)?")
FIXABLE = re.compile(r"\b(digits only|only digits|numbers only|no spaces|without spaces|remove (the )?(spaces|dashes|hyphens)|use the format|must be in the format|lowercase only|uppercase only)\b", re.I)
BARE = {"ok", "okay", "close", "dismiss", "got it", "yes", "no"}
VAGUE_YES = {"yes", "ok", "okay", "confirm", "continue", "proceed", "submit", "done"}
SURE = re.compile(r"are you sure|do you want to continue|confirm\??$", re.I)


def _kids(s, m):
    return [e for e in s.inside(m.id) if e.text.strip()] + ([m] if m.text.strip() else [])


def _buttons(s, m):
    return [e for e in s.inside(m.id) if e.kind in ("button", "button-primary", "link") and e.text.strip()]


def _messages(s):
    return s.of("error", "alert", "dialog")


# ================================================================ ERR-1
def facts_err_1(s):
    out = []
    ms = s.of("dialog", "alert")
    hits = [e for m in ms for e in _kids(s, m) if FIXABLE.search(e.text)]
    if ms:
        out.append(fact("%d of %d messages ask for a format the system could fix" % (len(hits), len(ms)), "none", not hits, ids(hits), "remove", len(hits), (None, 0)))
    return out


# ================================================================ ERR-2
def facts_err_2(s):
    out = []
    errs = [e for e in s.of("error")]
    near, away, in_dialog = [], [], []
    for e in errs:
        if any(e.id.startswith(d.id + ".") for d in s.of("dialog")):
            in_dialog.append(e)
        owner = next((f for f in s.of("field") if e.id.startswith(f.id + ".")), None)
        box = next((k for k in (s.inside(owner.id) if owner else []) if k.kind in ("input", "textarea", "select")), None)
        d = e.box[1] - box.box[3] if box is not None else None
        (near if d is not None and 0 <= d <= e.h else away).append(e)  # right under: closer than one line of the message
    if errs:
        out.append(fact("%d of %d error messages stand right under their field" % (len(near), len(errs)), "less than one line under the field", not away, ids(away or near), "gap", len(away), (None, 0)))
        out.append(fact("%d error messages stand in a dialog" % len(in_dialog), "none in a dialog", not in_dialog, ids(in_dialog), "place", len(in_dialog), (None, 0)))
    if len(errs) >= 2:
        summary = [a for a in s.of("alert") if re.search(r"\d", a.text) or any(re.search(r"\d", k.text) for k in s.inside(a.id))]
        out.append(fact("%d errors on the screen, %d summaries that give a count" % (len(errs), len(summary)), "one summary with the count", bool(summary), ids(summary or errs), "add", len(summary), ("summary",)))
    bad = []
    fields = [f for f in s.of("field") if any(k.kind == "error" for k in s.inside(f.id))]
    for f in fields:
        box = next((k for k in s.inside(f.id) if k.kind in ("input", "textarea", "select")), None)
        c = hue_sat(box.border) if box is not None and box.border else None
        if c is None or not ((c[0] <= 20 or c[0] >= 340) and c[1] >= 0.4):
            bad.append(box or f)
    if fields:
        out.append(fact("%d of %d fields with an error keep a plain edge" % (len(bad), len(fields)), "danger colour on the edge", not bad, ids(bad), "border", len(bad), (None, 0)))
    return out


# ================================================================ ERR-3
def facts_err_3(s):
    out = []
    ms = _messages(s)
    txt = [e for m in ms for e in _kids(s, m) if e.kind != "button" or True]
    blame = [e for e in txt if BLAME.search(e.text)]
    generic = [e for e in txt if GENERIC.search(e.text) or "!" in e.text]
    code = [e for e in txt if CODE_FIRST.search(e.text)]
    if ms:
        out.append(fact("%d texts blame the person" % len(blame), "none", not blame, ids(blame), "words", len(blame), (None, 0)))
        out.append(fact("%d texts use 'Oops', 'Something went wrong', '!' or lead with a code" % len(set(map(id, generic + code))), "plain cause and fix", not (generic or code), ids(generic + code), "words", len(generic) + len(code), (None, 0)))
    for m in s.of("dialog", "alert"):
        b = _buttons(s, m)
        way = [x for x in b if x.text.strip().lower() not in BARE]
        need = lo(lim("ERR-3", "errActionOptions"))
        out.append(fact("%d buttons beyond a bare OK" % len(way), "at least %s way forward" % (int(need) if need is not None else 1), len(way) >= (need if need is not None else 1), ids(way or b or [m]), "add", len(way), ("action",)))
        break
    return out


# ================================================================ ERR-4
def facts_err_4(s):
    out = []
    for m in s.of("dialog", "alert"):
        k = _kids(s, m)
        ask = [e for e in k if "?" in e.text]
        done = [e for e in k if re.search(r"\b(saved|success|successfully|done|complete|sent)\b", e.text, re.I)]
        undo = [e for e in s.inside(m.id) if re.search(r"\bundo\b", e.text, re.I)]
        out.append(fact("%d questions, %d success words, %d Undo buttons" % (len(ask), len(done), len(undo)), "", None, ids(ask + done + undo), "remove", len(ask) + len(done)))
        break
    return out


# ================================================================ ERR-5
def facts_err_5(s):
    out = []
    for m in s.of("dialog"):
        titles = [e for e in s.inside(m.id) if e.kind in ("title", "subtitle") and e.text.strip()]
        b = _buttons(s, m)
        title = titles[0] if titles else None
        vague = [x for x in b if x.text.strip().lower() in VAGUE_YES] + ([title] if title is not None and SURE.search(title.text) else [])
        counted = [x for x in ([title] if title is not None else []) + b if re.search(r"\d", x.text)]
        out.append(fact("%d title or button texts name a count; %d are vague" % (len(counted), len(vague)), "title and button name the object and the count", not vague and len(counted) >= 2, ids(vague) or ([title.id] if title is not None else [m.id]), "words", len(counted), (2, None)))
        shown = [e for e in s.inside(m.id) if e.kind in ("list", "table", "image", "media", "list-item", "card", "description-list")]
        out.append(fact("%d parts show the outcome before the commit" % len(shown), "a preview of what will happen", bool(shown), ids(shown or [m]), "add", len(shown), ("preview",)))
        break
    return out


# ================================================================ ERR-6
def facts_err_6(s):
    out = []
    for p in s.of("progress", "progress-bar", "progress-ring", "status-bar"):
        if p.kind != "progress" and any(p.id.startswith(o.id + ".") for o in s.of("progress", "status-bar")):
            continue
        near = [e for e in s.inside(p.id) + [x for x in s.elements if x.parent == p.parent and x is not p] if e.kind == "close" or (e.kind in ("button", "icon-button", "link") and re.search(r"cancel|stop|abort", e.text + " " + e.name, re.I))]
        out.append(fact("%d cancel controls beside the progress" % len(near), "a cancel beside the progress", bool(near), ids(near or [p]), "add", len(near), ("cancel",)))
        break
    return out


# ================================================================ ERR-8
def facts_err_8(s):
    return colour_only_fact(s, "ERR-8")


RULES = {
    "ERR-1": entry(("dialog", "alert"), [
        Q("last", "Is this message about something the system could not fix by itself (not a format it could strip, trim or infer)?",
          "The message is about a real problem the system cannot solve alone.", "The message blocks the person over spaces, dashes or casing that the system could handle.",
          name="Fix the input for the person", now="Messages that ask for a format the system could fix: {at}.", now0="A message blocks the person over a format the system could fix.",
          do="On {at}: strip the spaces and dashes yourself and accept the input.", done="The system accepts the input as typed",
          why="A person is blocked by a slip the machine could fix.")], facts_err_1,
        "Let the system fix what {at} asks for", "Errors are the last resort",
        say="The system accepts input the way people type it and fixes small slips itself."),
    "ERR-2": entry(("field", "form", "error"), [
        Q("near", "Does each error message stand right under its own field, on this screen?",
          "Each message sits under the field it speaks about.", "Messages are in a banner far from their field, in a dialog, or on another page.",
          name="Put each error under its field", now="Errors that are not right under their field: {at}.", now0="Some errors are far from their field.",
          do="On {at}: move each message right under the field it speaks about.", done="Each error stands under its field",
          why="A message far from its field makes readers hunt for the problem."),
        Q("edge", "Does each field with an error draw its edge in the danger colour?",
          "The edge and the message of a failing field both read as an error.", "A failing field looks the same as a good one.",
          name="Mark the failing field in red", now="Fields with an error and a plain edge: {at}.", now0="A failing field looks like a good one.",
          do="On {at}: draw the edge of each failing field in the error colour.", done="Failing fields have a red edge",
          why="Readers cannot see which field failed."),
        Q("count", "When several fields fail, does one line at the top give the count of fields to fix?",
          "One summary gives the count and links to the fields.", "Several errors show with no summary or count.",
          name="Add a count of the errors", now="Errors with no line that gives their count: {at}.", now0="Several errors show with no summary line.",
          do="Add a line at the top such as '2 fields need a fix', with links.", done="One line gives the count of errors",
          why="Readers do not know how many fields to fix.")], facts_err_2,
        "Put the error of {at} right under its field", "Errors stand beside their field",
        say="Each error stands under its own field, and the top says how many.", tags={'stand right under': 'near', 'stand in a dialog': 'near', 'summaries': 'count', 'plain edge': 'edge'}),
    "ERR-3": entry(("error", "alert", "dialog"), [
        Q("polite", "Is the message free of blame and of words such as 'invalid' or 'you must'?",
          "The message speaks of the case, never of the person's fault.", "The message blames the person ('invalid input', 'you must').",
          name="Remove the blame from the error", now="Texts that blame the person: {at}.", now0="The message blames the person.",
          do="On {at}: say what happened, not what the person did wrong.", done="The error never blames the person",
          why="Blame makes people feel they failed."),
        Q("plain", "Is the message free of 'Oops', exclamation marks and a code before the sentence?",
          "A plain sentence names the cause and what to do.", "The message says 'Oops' or 'Something went wrong', or opens with a code.",
          name="Cut 'Oops' and the error code", now="Texts with 'Oops', '!' or a code first: {at}.", now0="The message says 'Oops' or opens with a code.",
          do="On {at}: start with the cause and the fix. Move any code to the end.", done="The message opens with the cause and the fix",
          why="A code or a joke tells the person nothing to act on."),
        Q("way", "Does the message offer at least one concrete way forward beyond a bare OK?",
          "A button or a line says what to do next (retry, change, save as).", "Only an OK button dumps the problem back on the person.",
          name="Add a way forward to the error", now="The message {at} has no button beyond OK.", now0="Only an OK button stands under the message.",
          do="On {at}: add a button for the next step, such as 'Retry' or 'Save as'.", done="The error offers a way forward",
          why="The problem is handed back to the person with no help.")], facts_err_3,
        "Name the cause and the fix in {at}", "Errors say what to do next",
        say="An error says what happened and what to do next, in plain words.", tags={'blame': 'polite', 'Oops': 'plain', 'beyond a bare OK': 'way'}),
    "ERR-4": entry(("dialog", "alert"), [
        Q("ask", "Is this confirmation or success notice needed, or could the act just happen with an Undo?",
          "It guards a grave act, or it adds something the screen does not show.", "It asks about a routine, reversible act, or it announces a result the screen already shows.",
          name="Do the act, then offer Undo", now="The dialog {at} asks before a routine act.", now0="A dialog asks before a routine act.",
          do="On {at}: remove the question. Do the act and show 'Undo'.", done="The act happens at once with an Undo",
          why="People click Yes by habit, so the one question that matters is missed.")], facts_err_4,
        "Replace {at} with the act and an Undo", "Routine acts need no question",
        say="A routine act happens at once with an Undo, and is not asked first."),
    "ERR-5": entry(("dialog",), [
        Q("names", "Do the question and the commit button both name the object and the count (for example 'Delete 12 files')?",
          "Title and button name the object and how many.", "The dialog asks 'Are you sure?' and answers 'Yes' or 'OK'.",
          name="Name the object and the count", now="The dialog {at} does not name what it will do.", now0="The dialog asks 'Are you sure?' and answers 'Yes'.",
          do="Write the count in the title and on the button, such as 'Delete 12 files'.", done="Title and button name the object and count",
          why="'Are you sure?' hides what will be lost."),
        Q("preview", "Does the dialog show what will happen before the commit (a list, a sample, a summary)?",
          "A preview of the outcome stands in the dialog.", "Only words restate the act, with nothing to look at.",
          name="Show what will happen", now="The dialog {at} shows no preview of the result.", now0="The dialog shows no preview of the result.",
          do="On {at}: show the list or sample of what will change above the button.", done="The dialog shows what will happen",
          why="People confirm an act they cannot picture.")], facts_err_5,
        "Name the object and count in {at}", "Grave acts show a preview",
        say="A grave act shows a preview and names the object and the count.", tags={'name a count': 'names', 'outcome before': 'preview'}),
    "ERR-6": entry(("progress", "progress-bar", "progress-ring", "status-bar"), [
        Q("cancel", "Does the long operation show a cancel control beside its progress?",
          "A cancel sits next to the progress indicator.", "A long operation shows progress with no way to cancel.",
          name="Add a cancel to the progress", now="The progress {at} has no cancel.", now0="A long operation has no cancel.",
          do="On {at}: add a cancel button right beside the progress bar.", done="A cancel stands beside the progress",
          why="People wait and cannot stop a slow job.")], facts_err_6,
        "Put a cancel beside {at}", "Long operations can be cancelled",
        say="A long operation shows a cancel beside its progress."),
    "ERR-7": far("needs the text before the change", "Mark what the system changed", "System changes are marked"),
    "ERR-8": entry((), [
        Q("two", "Does each critical status show in two independent ways (colour plus icon or word), so one lost does not lose the fact?",
          "Critical statuses carry a word or an icon as well as a colour.", "A critical status is told by colour alone.",
          name="Add an icon or word to the status", now="Critical marks that show colour alone: {at}.", now0="A critical status is told by colour alone.",
          do="On {at}: add a word or an icon beside each mark.", done="Each critical status has two signs",
          why="If the colour is lost, the fact is lost.")], facts_err_8,
        "Add an icon or word to {at}", "Critical signals are redundant",
        say="A critical status is told in two ways, not by colour alone."),
    "ERR-9": far("needs a reload and a timeout", "Keep progress through a reload", "Work survives a reload"),
    "ERR-10": far("needs leaving the screen", "Ask before leaving unsaved work", "Leaving never drops typed work"),
}

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'ERR-7': 'Every change the system makes by itself is marked, and one click undoes just that change.',
    'ERR-9': 'What a person typed survives a reload, and a timed step warns before it ends.',
    'ERR-10': 'Leaving never drops typed work: the screen asks first and names both ways out.',
}.items():
    RULES[_id]["say"] = _say
