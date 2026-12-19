"""Questions and calculations for the subject "density and progressive disclosure" (11 rules). Helpers come from layout_balance.py."""
import re
import statistics

from .layout_balance import CARDS, PX, _atoms_in, _check, _fact, _hi, _ids, _lim, _lo, _merge, _n, _pl, _q, _sets, _want

FIELDS = ("field", "choice", "select", "search-field", "textarea", "upload", "color-picker")
BARE = ("input", "select", "checkbox", "radio", "switch", "textarea", "slider")
CONTROLS = ("button", "button-primary", "icon-button", "input", "select", "checkbox", "radio", "switch", "tab", "slider", "search")
JOINED = ("segment", "button-group", "tabs", "pagination", "button-row", "stepper", "time-scrubber")


def _inside_kind(s, e, kinds):
    p = s.get(e.parent)
    while p is not None:
        if p.kind in kinds: return True
        p = s.get(p.parent)
    return False


# ---- DENS-1 --------------------------------------------------------------------------------------------------
def facts_dens_1(s):
    out = []
    best = None
    for c in s.elements:
        if c.kind not in ("form", "filter-bar", "panel", "dialog", "section", "toolbar"): continue
        ctl = [e for e in s.inside(c.id) if e.kind in FIELDS or (e.kind in BARE and not _inside_kind(s, e, FIELDS))]
        if ctl and (best is None or len(ctl) > len(best[1])): best = (c, ctl)
    if best:
        c, ctl = best
        lt, ok = _check("DENS-1", "densInitialOptionsMax", "max", len(ctl))
        out.append(_fact("%s shows %s at once" % (c.name or c.kind, _pl(len(ctl), "control")), lt, ok, _ids(ctl[int(_hi(_lim("DENS-1", "densInitialOptionsMax")) or len(ctl)):]), "count", len(ctl), _want("DENS-1", "densInitialOptionsMax", "max"), "controls"))
    fold = [e for e in s.elements if e.kind in ("accordion", "more")]
    if best or fold:
        out.append(_fact("%d place%s fold away more content" % (len(fold), "" if len(fold) == 1 else "s"), "", None, _ids(fold), "add", len(fold), None, "places"))
    return out


# ---- DENS-2 --------------------------------------------------------------------------------------------------
def facts_dens_2(s):
    out = []
    n_min = _lo(_lim("DENS-2", "densDenseParentSiblingsMin"))
    best = None
    for p in [None] + s.elements:
        pid = "" if p is None else p.id
        kids = [e for e in s.children(pid) if e.kind != "divider"]
        if len(kids) < (n_min or 2): continue
        rows = sorted(kids, key=lambda e: e.box[1])
        gaps = [b.box[1] - a.box[3] for a, b in zip(rows, rows[1:]) if b.box[1] - a.box[3] > -PX and (min(b.box[2], a.box[2]) - max(b.box[0], a.box[0])) > PX]
        if len(gaps) < len(rows) - 1: continue                 # not one stack
        heads = [e for e in kids if e.kind in ("section-header", "title", "eyebrow")]
        divs = [e for e in s.children(pid) if e.kind == "divider"]
        pos = [g for g in gaps if g > PX]
        ratio = (max(pos) / min(pos)) if pos else 1.0
        if best is None or len(kids) > len(best[1]): best = (p, kids, heads, divs, ratio)
    if best:
        p, kids, heads, divs, ratio = best
        v = _lim("DENS-2", "densGroupGapRatioMin")
        grouped = bool(heads or divs) or (v is not None and ratio >= _lo(v))
        lt = "a heading, a divider or a group gap of %s times" % _n(_lo(v)) if v is not None else ""
        out.append(_fact("%d items in a row of one parent; %d heading%s, %d divider%s, gap ratio %.1f" % (len(kids), len(heads), "" if len(heads) == 1 else "s", len(divs), "" if len(divs) == 1 else "s", ratio),
                         lt, grouped if v is not None else None, _ids(kids), "gap", round(ratio, 1), _want("DENS-2", "densGroupGapRatioMin", "min"), "x"))
    for t in s.of("tabs"):
        tabs = [e for e in s.inside(t.id) if e.kind == "tab"]
        lt, ok = _check("DENS-2", "densTabsMax", "max", len(tabs))
        out.append(_fact("A row of %s" % _pl(len(tabs), "tab"), lt, ok, [t.id], "count", len(tabs), _want("DENS-2", "densTabsMax", "max"), "tabs"))
    return out


# ---- DENS-3 --------------------------------------------------------------------------------------------------
def facts_dens_3(s):
    out = []
    edged = [e for e in s.elements if e.border and e.kind in ("card", "panel", "dialog", "alert", "stat", "section", "popover")]
    nested = [e for e in edged if _inside_edged_box(s, e)]
    if edged: out.append(_fact("%d of %d edged boxes stand inside another edged box" % (len(nested), len(edged)), "", None, _ids(nested), "border", len(nested), None, "boxes"))
    pairs = []
    ctl = [e for e in s.elements if e.kind in CONTROLS and not _inside_kind(s, e, JOINED) and e.parent != ""]
    for i, a in enumerate(ctl):
        for b in ctl[i + 1:]:
            if a.parent != b.parent: continue
            dx = max(b.box[0] - a.box[2], a.box[0] - b.box[2])
            dy = max(b.box[1] - a.box[3], a.box[1] - b.box[3])
            if max(dx, dy) <= PX and min(dx, dy) < -PX: pairs.append((a, b))     # they touch or overlap along an edge, side by side or one above the other
    if ctl:
        lt, ok = _check("DENS-3", "densFlaggedPairsTarget", "exact", len(pairs))
        out.append(_fact("%d pair%s of controls touch with no gutter" % (len(pairs), "" if len(pairs) == 1 else "s"), lt, ok, [x.id for p in pairs for x in p], "gap", len(pairs), _want("DENS-3", "densFlaggedPairsTarget", "exact"), "pairs"))
    deep, most = list_depth(s)
    if deep:
        worst = max(d for d, _ in deep)
        too = [e for d, e in deep if d > NEST_MOST]
        f = _fact("Lists are nested %d deep" % worst, "at most %d" % NEST_MOST, not too, _ids(too), "depth", worst, (None, NEST_MOST), "")
        f.ask = "nest"                                # the fact measures this question of the rule, no other
        out.append(f)
    return out


NEST_MOST = 2          # a list inside a list inside a list is no list a person can scan: 2 deep is the most (of the 441 reference readings, 3 are 3 deep or more)


def list_depth(s):
    """([(depth, element)] for every list or tree, the deepest depth): the depth of a list is the number of lists or trees on its chain of parents, itself included."""
    out = []
    for e in s.elements:
        if e.kind in ("list", "tree"):
            d, p = 1, s.get(e.parent)
            while p is not None:
                d += 1 if p.kind in ("list", "tree") else 0
                p = s.get(p.parent)
            out.append((d, e))
    return out, max((d for d, _ in out), default=0)


def _inside_edged_box(s, e):
    p = s.get(e.parent)
    while p is not None:
        if p.border and p.kind in ("card", "panel", "dialog", "alert", "stat", "section", "popover"): return True
        p = s.get(p.parent)
    return False


def _inside_kind_edge(s, e):
    p = s.get(e.parent)
    while p is not None:
        if p.border: return True
        p = s.get(p.parent)
    return False


# ---- DENS-4 --------------------------------------------------------------------------------------------------
def facts_dens_4(s):
    out = []
    for m in _sets(s, "list-item", "card"):
        hit = []
        for e in m:
            a = sorted(_atoms_in(s, e), key=lambda x: x.box[0])
            if len(a) >= 2 and a[0].kind == "icon" and a[-1].kind in ("more", "icon-button"): hit.append(e)
        if hit:
            out.append(_fact("%d of %d lines have a plain icon at the start and a menu button at the end" % (len(hit), len(m)), "", None, _ids(hit), "icon", len(hit), None, "lines"))
            break
    return out


# ---- DENS-5 --------------------------------------------------------------------------------------------------
def facts_dens_5(s):
    ctl = [e for e in s.elements if e.kind in CONTROLS]
    if not ctl: return []
    off = [e for e in ctl if e.state == "disabled"]
    return [_fact("%d of %d controls are disabled" % (len(off), len(ctl)), "", None, _ids(off), "state", len(off), None, "controls")]


# ---- DENS-6 --------------------------------------------------------------------------------------------------
def facts_dens_6(s):
    out = []
    filled = [e for e in s.elements if e.kind == "button-primary"]
    if filled:
        lt, ok = _check("DENS-6", "densCompetingMax", "max", len(filled))
        out.append(_fact("Filled buttons on this screen: %d" % len(filled), lt, ok, _ids(filled[1:]), "count", len(filled), _want("DENS-6", "densCompetingMax", "max"), "buttons"))
    car = [e for e in s.elements if e.kind in ("carousel", "alert") and e.level != "atom" and e.parent == ""]
    if car: out.append(_fact("%d banner%s or carousel%s stand at the top level" % (len(car), "" if len(car) == 1 else "s", "" if len(car) == 1 else "s"), "", None, _ids(car), "count", len(car), None, "banners"))
    return out


# ---- DENS-7 --------------------------------------------------------------------------------------------------
def facts_dens_7(s):
    blocks = {}
    for c in s.elements:
        if c.kind not in ("form", "section", "panel", "card", "dialog"): continue
        lab = tuple(e.text.strip().lower() for e in s.inside(c.id) if e.kind == "label" and e.text and _inside_kind(s, e, FIELDS))
        if len(lab) >= 3: blocks.setdefault(lab, []).append(c)
    dup = [(lab, v) for lab, v in blocks.items() if len(v) >= 2]
    if not dup: return []
    lab, v = max(dup, key=lambda q: len(q[0]))
    return [_fact("%d blocks ask for the same %d fields" % (len(v), len(lab)), "no field asked twice", False, _ids(v), "remove", len(v), (1, 1), "blocks")]


# ---- DENS-8 --------------------------------------------------------------------------------------------------
def facts_dens_8(s):
    icon_only = [e for e in s.elements if e.kind == "icon-button" and not e.text and not any(a.text for a in s.inside(e.id))]
    out = []
    if icon_only: out.append(_fact("%d controls are an icon with no visible word" % len(icon_only), "", None, _ids(icon_only), "add", len(icon_only), ("label",), "controls"))
    for b in s.of("bottom-nav"):
        items = s.children(b.id)
        bare = [e for e in items if not e.text and not any(a.text for a in s.inside(e.id))]
        out.append(_fact("%d of %d places of the foot bar show no word" % (len(bare), len(items)), "", None, [b.id] + _ids(bare), "words", len(bare), None, "places"))
    return out


# ---- DENS-11 -------------------------------------------------------------------------------------------------
def facts_dens_11(s):
    out = []
    for m in _sets(s, *CARDS):
        if len(m) < 3: continue
        k = [len(_atoms_in(s, e)) for e in m]
        out.append(_fact("Each of %d like items shows %s things at rest, the fullest %d" % (len(m), _n(statistics.median(k)), max(k)), "", None, _ids(m), "remove", max(k), None, "things"))
        break
    return out


RULES = {
    "DENS-1": {"seen": "still", "about": ("form", "filter-bar", "panel", "dialog", "section", "accordion"),
               "ask": [_q("first", "Does the first screen show only what the current step needs?",
                          "The common choices are in view, and the rare ones wait behind a clear control that opens them in place.",
                          "A long set of choices of equal weight is shown at once, with nothing held back for a second tier."),
                       _q("answers", "Is what most readers came for in view, not hidden in an accordion, a carousel or a sideways row?",
                          "The main content stands in the open; only the second tier is folded away.",
                          "The content the page exists for sits behind an accordion, a carousel or a sideways-scrolling row.")],
               "facts": facts_dens_1, "fix": "Fold the rare controls of {at} behind one control", "kept": "Only the current step is shown"},
    "DENS-2": {"seen": "still", "about": (),
               "ask": [_q("chunks", "Is each long run of items split into labelled groups by a heading, a divider or a larger gap?",
                          "Long runs of items are broken into groups, and the gap between groups is clearly larger than inside them.",
                          "Five or more items stand in one block with no heading, no divider and one even spacing."),
                       _q("tabs", "Does a row of tabs stay short, with a larger set moved to a grouped list or a select?",
                          "The row of tabs is short enough to see at once.",
                          "The tab row is so long that it wraps or scrolls.")],
               "facts": facts_dens_2, "fix": "Group the items of {at} with headings", "kept": "Long runs are chunked"},
    "DENS-3": {"seen": "still", "about": (),
               "ask": [_q("ink", "Is everything on the screen needed, with no frame, line or tint that spacing already says?",
                          "Spacing carries the grouping; each line or box adds something.",
                          "Boxes, rules between every row and tints repeat what spacing already shows."),
                       _q("nest", "Are lists nested no deeper than two levels?",
                          "A list holds at most one more list inside it.",
                          "A list inside a list inside a list."),
                       _q("gutter", "Do neighbouring controls keep a clear gutter between them?",
                          "Controls have a consistent gap, so one is not hit by mistake.",
                          "Neighbouring controls touch or overlap.")],
               "facts": facts_dens_3, "fix": "Remove the extra frames around {at}", "kept": "Every element earns its place"},
    "DENS-4": {"seen": "still", "about": ("list-item", "card"),
               "ask": [_q("merge", "Does one element do two related jobs where it could, instead of one control for each?",
                          "The icon shows the real content and also opens the actions of its row.",
                          "A decorative icon stands beside a separate menu button for the same row.")],
               "facts": facts_dens_4, "fix": "Let the icon of {at} also open its actions", "kept": "One element serves several purposes"},
    "DENS-5": {"seen": "still", "about": (),
               "ask": [_q("status", "Can you tell the status, the available actions and the result of the last act from this picture alone?",
                          "Status, what can be done and the result of the last act are all in view.",
                          "Something must be hovered, clicked or asked to learn the status or what is possible."),
                       _q("sink", "Is every control on the screen relevant now, with the unavailable ones hidden or nested?",
                          "Only the relevant controls show; a few that apply after the next step are dimmed.",
                          "Many inert controls sit at full weight, or many dimmed ones fill the screen.")],
               "facts": facts_dens_5, "fix": "Hide the controls of {at} that do not apply now", "kept": "Only relevant controls show"},
    "DENS-6": {"seen": "still", "about": ("button-primary", "carousel", "alert"),
               "ask": [_q("compete", "Does one main action lead the top of the screen, with no group of equal rivals?",
                          "One primary action is tied to the main task; other promotions are low in weight.",
                          "Three or more calls to action of near equal weight compete for the top of the screen.")],
               "facts": facts_dens_6, "fix": "Keep one filled button, demote {at}", "kept": "One main action leads the top"},
    "DENS-7": {"seen": "still", "about": (),
               "ask": [_q("twice", "Is each piece of data asked once, with nothing the system already holds asked again?",
                          "A repeated block collapses into a same-as choice.",
                          "The same fields stand twice, such as two blank address forms."),
                       _q("inside", "Is the copy free of the system's own words, such as raw statuses, codes and file paths?",
                          "Every word speaks the person's goal.",
                          "Raw statuses, error codes, file names or paths appear in the words.")],
               "facts": facts_dens_7, "fix": "Collapse the repeated fields of {at}", "kept": "Nothing is asked twice"},
    "DENS-8": {"seen": "still", "about": ("icon-button", "bottom-nav", "toolbar", "tabs"),
               "ask": [_q("labels", "Does every icon-only control beyond home, search, back, close and menu carry a visible word?",
                          "Every less common icon has its word beside or under it, or sits in a labelled More menu.",
                          "A row of icons stands with no words, so the person must guess each one.")],
               "facts": facts_dens_8, "fix": "Add a word to each icon of {at}", "kept": "Icons carry their words"},
    "DENS-9": {"seen": "needs usage data and tap counts", "about": (), "ask": [], "facts": None, "fix": "Move rare acts a few taps deeper", "kept": "Frequent acts stay close at hand"},
    "DENS-10": {"seen": "still", "about": (),
                "ask": [_q("layers", "Does the way content is layered fit how its parts relate: steps, tree, parallel tabs or overlay?",
                           "Sequences use steps, hierarchies use a tree, and detail that needs its parent stays in an overlay.",
                           "Hierarchical data is one flat scroll, flat content is forced into steps, or a small detail takes a whole page.")],
                "facts": None, "fix": "Layer {at} by how its parts relate", "kept": "Layers match the content"},
    "DENS-11": {"seen": "still", "about": ("card", "list-item", "stat", "event", "profile"),
                "ask": [_q("rest", "Does each item at rest show only who it is and one key value, leaving the full detail for a selection?",
                           "Items show their identity and one key value; selection brings the full record into its own region.",
                           "Every item shows its whole record at rest, so the screen reads as a wall."),
                        _q("dense", "Where the screen must be full, does it answer on one view with more than bare values?",
                           "A dense screen shows facts as pictures, with what answers the next question.",
                           "Rows hold a few bare values and nothing that answers what comes next.")],
                "facts": facts_dens_11, "fix": "Show less of {at} at rest", "kept": "The rest state shows identity and one value"},
}


TEXT = {
    ("DENS-1", "first"): ("Fold the rare controls away", "{n} controls are more than a first screen needs.", "A long set of equal choices shows at once.",
                          "Keep the common choices in view. Put {at} behind a More link that opens in place.", "Only the common controls show", "A wall of choices hides the two that people use."),
    ("DENS-1", "answers"): ("Bring the main content out", "The content people came for sits in a fold-away part.", "The main content is behind an accordion or a sideways row.",
                            "Show the main content in the open. Fold away only the extras.", "The main content stands in the open", "People who do not open the fold never see what they came for."),
    ("DENS-2", "chunks"): ("Group the long run of items", "{now} items stand in one block with no heading and no divider.", "A long run of items stands in one block.",
                           "Split {at} into groups. Give each a heading and a larger gap above it.", "Long runs are split into groups", "A long ungrouped block is skipped, not read."),
    ("DENS-2", "tabs"): ("Shorten the row of tabs", "The row holds {now} tabs.", "The row of tabs is too long to see at once.",
                         "Keep {want} tabs. Move the rest into a select or a grouped list.", "The tab row is short", "Tabs that wrap or scroll hide the one people want."),
    ("DENS-3", "ink"): ("Remove the extra frames", "{n} of the boxes with an edge lie inside another box with an edge.", "Frames, lines or tints repeat what space already shows.",
                        "Remove the border from {at}. Let space show what belongs together.", "Space alone groups the content", "Frames inside frames add noise and no meaning."),
    ("DENS-3", "nest"): ("Flatten the nested lists", "Lists are nested {now} deep; {want} is the most.", "A list sits inside a list inside a list.",
                         "Merge {at} into the list that holds it, or give it its own heading.", "Lists are nested {want} deep at most", "Lists three deep are hard to scan: each level hides the one above."),
    ("DENS-3", "gutter"): ("Space the touching controls", "{n} pairs of controls touch with no gap: {at}.", "Neighbouring controls touch or overlap.",
                           "Put a gap of the same size between {at}.", "Every control has a gap around it", "Controls that touch are pressed by mistake."),
    ("DENS-4", "merge"): ("Merge the icon and the menu button", "{n} lines have a plain icon at the start and a menu button at the end.", "A decorative icon stands beside a separate menu button.",
                          "Show the real content picture as the icon, and let it open the menu of {at}.", "One element does both jobs", "Two controls for one row take room and add clutter."),
    ("DENS-5", "status"): ("Show the state in words", "The state or the next act cannot be read from the screen alone.", "Something must be hovered or clicked to learn the state.",
                           "Write the state and the available acts on the screen.", "State and acts can be read at once", "A hidden state makes people click to find out."),
    ("DENS-5", "sink"): ("Hide the controls that do not apply", "{n} of the controls are disabled and stay in view.", "Many controls that do not apply stand at full weight.",
                         "Hide {at}. Dim only the one or two that apply after the next step.", "Only the controls that apply show", "A row of dead buttons makes people wonder what is broken."),
    ("DENS-6", "compete"): ("Keep one filled button", "{now} filled buttons compete: {at} are extra.", "Several calls to action have the same weight.",
                            "Keep the main action filled. Draw {at} as outlines or links.", "One main action leads", "With several equal buttons, nobody knows which to press first."),
    ("DENS-7", "twice"): ("Ask each thing once", "{n} blocks ask for the same fields.", "The same fields stand twice.",
                          "Replace the {n} repeated blocks with a same-as choice, hidden by default.", "Each field is asked once", "Asking twice for what the system holds wastes the person's time."),
    ("DENS-7", "inside"): ("Remove the system words", "Raw statuses, codes or file paths appear in the words.", "The copy holds the system's own words.",
                           "Rewrite the words to say what it means for the person.", "All words speak the person's goal", "People cannot act on a code they do not know."),
    ("DENS-8", "labels"): ("Add a word to each icon", "{now} controls are an icon with no visible word.", "A row of icons stands with no words.",
                           "Write a short label beside {at}, or fold the rare ones into a labelled More menu.", "Each icon has its word", "A symbol alone leaves people guessing."),
    ("DENS-10", "layers"): ("Nest the related items", "Items that belong under a parent stand in one flat list.", "A tree of items is shown flat, or flat content is forced into steps.",
                            "Nest the children under their parent. Open them only when asked.", "Layers match the content", "A flat list hides which item belongs to which."),
    ("DENS-11", "rest"): ("Show less at rest", "Each of the items shows about {now} things at rest.", "Every item shows its whole record before anyone picks it.",
                          "Cut each item from {now} things to a name and one key figure. Open the rest on a press.", "Items show a name and one figure", "A screen that shows everything reads as a wall."),
    ("DENS-11", "dense"): ("Add a picture to dense rows", "Rows hold a few bare values and nothing that answers what comes next.", "A dense screen shows only bare values.",
                           "Add a small bar or trend beside the figure in {at}.", "Rows answer the next question", "Bare values make people open each row."),
}

SAY = {
    "DENS-1": "Only what the current step needs is in view; the rest opens on request.",
    "DENS-2": "Long runs of items and tab rows are split into labelled groups.",
    "DENS-3": "Every line, box and tint earns its place, and controls do not touch.",
    "DENS-4": "One element can do two related jobs.",
    "DENS-5": "The screen shows its state and only the controls that apply now.",
    "DENS-6": "One main action leads the screen, and other offers stay small.",
    "DENS-7": "The screen asks for each fact once, in the person's own words.",
    "DENS-8": "Each icon has a short word beside it.",
    "DENS-10": "Content is layered the way its parts relate.",
    "DENS-11": "At rest each item shows a name and one key figure, and dense rows a picture.",
}
_merge(RULES, TEXT, SAY)

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'DENS-9': 'The act used all the time stays within reach; rare acts go in a labelled menu.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('DENS-1', 'answers'), ('DENS-5', 'status'), ('DENS-7', 'inside'), ('DENS-10', 'layers')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False

for _sid, _skey in [('DENS-5', 'sink')]:  # no value or named part to give: the change stays possible
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
