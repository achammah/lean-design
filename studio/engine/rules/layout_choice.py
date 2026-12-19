"""Questions and calculations for the subject "layout choice" (9 rules). Helpers come from layout_balance.py."""
from .layout_balance import (PX, _area, _atoms_in, _check, _columns, _cx, _cy, _fact, _hi, _ids, _lim, _merge, _n, _pl, _q, _regions, _sets, _want)

VIEWS = {"stat-row": "figures", "stat": "figures", "chart": "chart", "table": "table", "list": "list", "card-grid": "cards", "kanban": "board",
         "calendar": "calendar", "tree": "tree", "map": "map", "timeline": "timeline", "feed": "feed", "gallery": "pictures", "diagram": "diagram"}


def _limit_for_device(rid, s, names):
    """The typed value of the device of the screen: names = (phone, tablet, desktop)."""
    return {"phone": names[0], "tablet": names[1]}.get(s.device, names[2])


# ---- CHOICE-2 ------------------------------------------------------------------------------------------------
def facts_choice_2(s):
    if not (s.kind or s.frame or s.arrangement): return []
    return [_fact("Job: %s; frame: %s; arrangement: %s" % (s.kind or "unnamed", s.frame or "unnamed", s.arrangement or "unnamed"), "", None, [], "kind", s.arrangement or "", None, "")]


# ---- CHOICE-3 ------------------------------------------------------------------------------------------------
def facts_choice_3(s):
    if s.device != "phone": return []
    out = []
    wide = [e for e in s.elements if e.box[2] > s.width + PX]
    out.append(_fact("%d item%s run past the side of the phone screen" % (len(wide), "" if len(wide) == 1 else "s"), "none", not wide, _ids(wide), "width", len(wide), (0, 0), "items"))
    for n in s.of("side-nav"):
        out.append(_fact("The side menu takes %d%% of the phone width" % round(100 * n.w / s.width), "", None, [n.id], "width", round(100 * n.w / s.width), None, "%"))
    for t in s.of("table"):
        heads = [e for e in s.inside(t.id) if e.kind == "column-head"]
        if heads: out.append(_fact("A table of %d columns stands on the phone" % len(heads), "", None, [t.id], "count", len(heads), None, "columns"))
    return out


# ---- CHOICE-4 ------------------------------------------------------------------------------------------------
def facts_choice_4(s):
    n, at = _columns(s)
    if not at: return []
    name = _limit_for_device("CHOICE-4", s, ("choicePhoneColumns", "choiceTabletColumns", "choiceDesktopColumns"))
    lt, ok = _check("CHOICE-4", name, "exact" if s.device == "phone" else "max", n)
    return [_fact("%d region%s of content stand side by side on the %s" % (n, "" if n == 1 else "s", s.device), lt, ok, _ids(sorted(at, key=lambda e: e.w)[:max(0, n - int(_hi(_lim("CHOICE-4", name)) or n))]), "count", n, _want("CHOICE-4", name, "exact" if s.device == "phone" else "max"), "columns")]


# ---- CHOICE-5 ------------------------------------------------------------------------------------------------
def facts_choice_5(s):
    out = []
    if s.device == "desktop":
        for n in s.of("side-nav"):
            if not any(a.text for a in _atoms_in(s, n)): continue       # a menu of icons only is not a menu of words
            share = 100.0 * n.w / s.width if s.width else 0
            lt, ok = _check("CHOICE-5", "choiceMenuShare", "range", share, "%")
            out.append(_fact("The side menu takes %d%% of the window width (%d px)" % (round(share), round(n.w)), lt, ok, [n.id], "width", round(share), _want("CHOICE-5", "choiceMenuShare", "range"), "%"))
    for b in s.of("bottom-nav"):
        k = len(s.children(b.id))
        lt, ok = _check("CHOICE-5", "choiceFootPlaces", "range", k)
        out.append(_fact("The foot bar holds %s" % _pl(k, "place"), lt, ok, [b.id], "count", k, _want("CHOICE-5", "choiceFootPlaces", "range"), "places"))
    return out


# ---- CHOICE-6 ------------------------------------------------------------------------------------------------
def facts_choice_6(s):
    found = {}
    for e in s.elements:
        v = VIEWS.get(e.kind)
        if v and not any(e.id.startswith(o.id + ".") for o in found.values()): found.setdefault(v, e)
    if not found: return []
    name = "choiceViewsDesktop" if s.device == "desktop" else "choiceViewsSmall"
    lt, ok = _check("CHOICE-6", name, "max", len(found))
    return [_fact("%d ways to draw sets: %s" % (len(found), ", ".join(sorted(found))), lt, ok, _ids(sorted(found.values(), key=_area)[:max(0, len(found) - int(_hi(_lim("CHOICE-6", name)) or len(found)))]), "count", len(found), _want("CHOICE-6", name, "max"), "views")]


# ---- CHOICE-7 ------------------------------------------------------------------------------------------------
def facts_choice_7(s):
    figs = [e for e in s.elements if e.kind in ("stat-row", "stat", "chart") and not any(e.id.startswith(p.id + ".") for p in s.elements if p.kind in ("table", "list"))]
    lists = [e for e in s.elements if e.kind in ("table", "list")]
    if not figs or not lists: return []
    f, l = min(figs, key=lambda e: e.box[1]), min(lists, key=lambda e: e.box[1])
    above = f.box[1] < l.box[1] - PX
    return [_fact("The %s starts %d px %s the %s" % (f.name.lower(), abs(round(l.box[1] - f.box[1])), "above" if above else "below", l.name.lower()),
                  "figures first in reading order", above, [f.id, l.id], "order", "list first" if not above else "figures first", ("figures first",), "")]


# ---- CHOICE-8 ------------------------------------------------------------------------------------------------
def facts_choice_8(s):
    out = []
    for m in _sets(s, "list-item"):
        first = []
        for e in m:
            a = sorted(_atoms_in(s, e), key=lambda x: x.box[0])
            if a: first.append(a[0])
        if len(first) < 3: continue
        obj = [a for a in first if a.kind in ("icon", "avatar", "logo", "checkbox", "image", "dot", "progress-ring", "flag")]
        icons = [a for a in obj if a.kind == "icon"]
        out.append(_fact("%d of %d lines start with an object; %d with a plain icon" % (len(obj), len(first), len(icons)), "", None, [a.id for a in icons] or _ids(first), "icon", len(icons), None, "lines"))
        break
    return out


# ---- CHOICE-9 ------------------------------------------------------------------------------------------------
def facts_choice_9(s):
    layers = [e for e in s.elements if e.kind in ("dialog", "popover", "menu")]
    if not layers: return []
    lt, ok = _check("CHOICE-9", "choiceOpenLayers", "max", len(layers))
    out = [_fact("%d layer%s open over the page" % (len(layers), "" if len(layers) == 1 else "s"), lt, ok, _ids(layers[1:]), "count", len(layers), _want("CHOICE-9", "choiceOpenLayers", "max"), "layers")]
    if s.device == "phone":
        for d in s.of("dialog"):
            q = [e for e in s.inside(d.id) if e.kind in ("field", "input", "select", "textarea", "choice")]
            a = [e for e in s.inside(d.id) if e.kind in ("button", "button-primary")]
            out.append(_fact("The dialog holds %d questions and %d acts" % (len(q), len(a)), "", None, [d.id], "count", len(q), None, "questions"))
    return out


RULES = {
    "CHOICE-1": {"seen": "needs the design file, not the picture", "about": (), "ask": [], "facts": None, "fix": "Name frame, screen, arrangement and views", "kept": "The layout is named part by part"},
    "CHOICE-2": {"seen": "still", "about": (),
                 "ask": [_q("usual", "Does the screen use the frame and the arrangement that most screens of its job take?",
                            "The frame and arrangement are the usual ones for this job, or the content plainly asks for another.",
                            "The screen leaves the usual frame and arrangement of its job with no property of the content behind it.")],
                 "facts": facts_choice_2, "fix": "Return to the usual frame of this job", "kept": "Starts from the usual layout of its job"},
    "CHOICE-3": {"seen": "still", "about": (),
                 "ask": [_q("redrawn", "On this phone screen, is each region drawn for the phone, not the desktop screen made narrow?",
                            "Menu, tables and detail take a phone form: a foot bar, lines as name and facts, detail on its own screen.",
                            "A side menu is squeezed to a strip, or a table with many columns scrolls sideways.")],
                 "facts": facts_choice_3, "fix": "Draw {at} again for the phone", "kept": "The phone screen is drawn for the phone"},
    "CHOICE-4": {"seen": "still", "about": (),
                 "ask": [_q("columns", "Does the screen keep to the number of side by side columns that its device takes, leaving out the menu?",
                            "A phone shows one column, a tablet up to two, a desktop up to three beside its menu.",
                            "More columns stand side by side than the device takes, such as list, record, feed and help together.")],
                 "facts": facts_choice_4, "fix": "Cut the extra columns", "kept": "Columns fit the device"},
    "CHOICE-5": {"seen": "still", "about": ("side-nav", "bottom-nav"),
                 "ask": [_q("menu", "Does the side menu of words keep a fitting share of the window?",
                            "The menu is neither a thin strip of squeezed words nor a wide slab.",
                            "The menu takes far too much or too little of the window width."),
                         _q("foot", "Does the foot bar of a phone hold few places, the rest behind the last one?",
                            "The foot bar holds a few places, and further ones sit behind the last.",
                            "The foot bar holds too many places to touch with ease.")],
                 "facts": facts_choice_5, "fix": "Set the menu to a fitting width", "kept": "The menu keeps its size"},
    "CHOICE-6": {"seen": "still", "about": (),
                 "ask": [_q("views", "Does the screen draw its sets in few ways, such as figures, one chart and one list?",
                            "Sets use a few views, and each view earns its place.",
                            "Figures, chart, ring, table, cards and feed all share one screen.")],
                 "facts": facts_choice_6, "fix": "Cut the kinds of view", "kept": "Few ways to draw sets"},
    "CHOICE-7": {"seen": "still", "about": ("stat-row", "stat", "chart", "table", "list"),
                 "ask": [_q("above", "Do the figures or the picture stand above the list that they sum up?",
                            "The total, the figures or the chart come first, and the list that they sum up follows.",
                            "A list stands above its own sum, such as a table with the total under its last line.")],
                 "facts": facts_choice_7, "fix": "Put the figures above the list", "kept": "Figures stand above their list"},
    "CHOICE-8": {"seen": "still", "about": ("list-item", "list"),
                 "ask": [_q("object", "Does each line start with a small object that tells its kind or state, not one generic icon repeated?",
                            "Lines start with a face, a logo, a ring or an icon that differs by kind or state.",
                            "Many lines start with the same generic icon, which tells nothing.")],
                 "facts": facts_choice_8, "fix": "Start {at} with the name or a real object", "kept": "Each line starts with its object"},
    "CHOICE-9": {"seen": "still", "about": ("dialog", "popover", "menu"),
                 "ask": [_q("one", "Is only one layer open over the page?",
                            "One layer is open, rising from the foot on a phone or hanging from its control on a desktop.",
                            "A second layer stands over the first, such as a date box over a filter box over a list."),
                         _q("phone", "On a phone, does a box in the middle hold at most one question and two acts?",
                            "A box in the middle holds one question and two acts; anything more fills the screen or rises from the foot.",
                            "A box in the middle of the phone holds several questions and acts.")],
                 "facts": facts_choice_9, "fix": "Close the extra layer", "kept": "One layer, from its own place"},
}


TEXT = {
    ("CHOICE-2", "usual"): ("Return to the usual layout", "This screen does not use the usual frame and arrangement of its job.", "The layout leaves the usual choice of its job for no reason in the content.",
                            "Use the usual frame and arrangement. Put the new idea inside it.", "The layout is the usual one for its job", "People know the usual layout and find their way at once."),
    ("CHOICE-3", "redrawn"): ("Redraw the page for the phone", "{n} items run past the phone width, or a side menu is squeezed to a strip.", "The phone screen is the desktop screen made narrow.",
                              "Fix the {n} items that overrun: a bar of places at the foot, short table lines.", "Each part has a phone form", "A narrowed desktop screen scrolls sideways and its buttons are hard to hit."),
    ("CHOICE-4", "columns"): ("Cut the extra columns", "{n} columns too many stand side by side.", "More columns stand side by side than this device takes.",
                              "Keep {want} columns. Move {at} behind a tab.", "Columns fit the device", "Too many columns leave each one too narrow to read."),
    ("CHOICE-5", "menu"): ("Set the side menu width", "The side menu takes {now} of the window.", "The side menu takes too much or too little of the window.",
                           "Set the side menu to {want} of the window width.", "The side menu takes a fitting share", "A wide menu takes room from the work, and a thin one squeezes its words."),
    ("CHOICE-5", "foot"): ("Cut the foot bar places", "The foot bar holds {now} places.", "The foot bar holds too many places to touch with ease.",
                           "Keep {want} places. Put the others behind the last place.", "The foot bar holds {want} places or fewer", "Small touch targets in a crowded bar are pressed by mistake."),
    ("CHOICE-6", "views"): ("Cut the kinds of view", "The screen draws sets in {now} ways. {n} too many.", "Too many kinds of chart, table and list share the screen.",
                            "Keep {want} ways to draw sets. Move {at} to a page of its own.", "Few ways to draw sets", "A screen with six views makes people hunt for the one that answers them."),
    ("CHOICE-7", "above"): ("Put the figures above the list", "{at} stands below the list that it sums up.", "A list stands above its own total.",
                            "On {at}: move the figures above the list, so the answer comes first.", "The figures come before the list", "People read the answer first and the lines behind it second."),
    ("CHOICE-8", "object"): ("Vary the first object of each line", "{n} lines start with a plain icon.", "Many lines start with the same icon.",
                             "Start each line with a face, a logo or a state ring. Drop the icon from {at} if none fits.", "Each line starts with its own object", "One icon on every line tells nothing, so the eye skips it."),
    ("CHOICE-9", "one"): ("Open one layer at a time", "{n} layers stand over the first one.", "A second layer is open over the first.",
                          "Close {at}. Put its choice inside the first layer.", "One layer is open", "A box over a box hides where the person is and how to go back."),
    ("CHOICE-9", "phone"): ("Slim the box on the phone", "The box in the middle of the phone holds {now} questions.", "A box in the middle of the phone holds several questions.",
                            "Use a sheet from the foot, or a screen of its own, for {at}.", "The box holds one question and two acts", "A crowded box on a phone covers the page and is hard to close."),
}

SAY = {
    "CHOICE-2": "A screen starts from the usual layout of its job.",
    "CHOICE-3": "A phone screen is drawn again for the phone, not made by shrinking the desktop.",
    "CHOICE-4": "A phone shows one column, a tablet two, and a desktop three beside its menu.",
    "CHOICE-5": "The side menu takes a fitting share of the window; the foot bar has few places.",
    "CHOICE-6": "A screen draws its sets in few ways.",
    "CHOICE-7": "The figures stand above the list that they sum up.",
    "CHOICE-8": "Each line starts with a small object that tells it apart.",
    "CHOICE-9": "One layer is open over a page, and it opens from its own place.",
}
_merge(RULES, TEXT, SAY)

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'CHOICE-1': 'The layout is named part by part before drawing: frame, screen, arrangement, view, layer.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('CHOICE-2', 'usual')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
