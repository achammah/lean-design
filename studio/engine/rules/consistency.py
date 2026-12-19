"""Questions and calculations for the subject "cross surface consistency" (9 rules). Helpers come from layout_balance.py.
One screen shows one half of consistency: the same role treated alike on this screen. What needs a second screen is marked so."""
import re
from collections import Counter, defaultdict

from .layout_balance import PX, _check, _fact, _hi, _ids, _lim, _merge, _n, _pl, _q, _want

ROLES = ("button-primary", "button", "icon-button", "tag", "badge", "tab", "input", "select", "field", "card", "alert", "panel", "stat", "list-item", "dialog")
CORNERED = ("button-primary", "button", "input", "select", "field", "card", "panel", "tag", "dialog", "alert", "search-field")


def _look(e):
    """The treatment of one element: ground, edge, corner, shadow. A chosen or disabled one is left out (a state is a reason)."""
    return (e.fill or "", e.border or "", e.radius if e.radius is not None else -1, bool(e.shadow))


def _roles(s):
    by = defaultdict(list)
    for e in s.elements:
        if e.kind in ROLES and e.state not in ("active", "disabled"): by[e.kind].append(e)
    return by


def _words(look):
    fill, border, radius, shadow = look
    return ", ".join(x for x in (("ground " + fill) if fill else "", ("edge " + border) if border else "", ("corner %s px" % _n(radius)) if radius >= 0 else "", "shadow" if shadow else "") if x) or "plain"


# ---- XCON-1 --------------------------------------------------------------------------------------------------
def facts_xcon_1(s):
    rows = []
    for kind, es in _roles(s).items():
        if len(es) < 2: continue
        c = Counter(_look(e) for e in es)
        if len(c) > 1: rows.append((len(c), kind, es, c))
    rows.sort(key=lambda r: -r[0])
    out = []
    for n, kind, es, c in rows[:4]:
        usual = c.most_common(1)[0][0]
        lt, ok = _check("XCON-1", "xconTreatmentsPerRole", "max", n)
        out.append(_fact("%d %s are drawn in %d ways" % (len(es), kind.replace("-", " ") + "s", n), lt, ok, [e.id for e in es if _look(e) != usual], "kind", n, _want("XCON-1", "xconTreatmentsPerRole", "max"), "ways"))
    return out


# ---- XCON-2 --------------------------------------------------------------------------------------------------
def facts_xcon_2(s):
    out = []
    rad = [(e, e.radius) for e in s.elements if e.kind in CORNERED and e.radius is not None]
    if rad:
        vals = sorted({round(r) for _, r in rad})
        square = [e for e, r in rad if r <= PX]
        rounded = [e for e, r in rad if r > PX]
        mixed = bool(square and rounded)
        out.append(_fact("Corner radii in use: %s px%s" % (", ".join(_n(v) for v in vals[:6]), "; square and rounded mixed" if mixed else ""), "", None if not mixed else False,
                         _ids((square if len(square) < len(rounded) else rounded) if mixed else [e for e, _ in rad]), "radius", len(vals), None, "radii"))
    fills = {e.fill for e in s.of("button-primary") if e.fill}
    if len(fills) >= 1:
        out.append(_fact("Main buttons use %d colour%s" % (len(fills), "" if len(fills) == 1 else "s"), "one accent for main actions", len(fills) == 1, [e.id for e in s.of("button-primary") if e.fill != Counter(x.fill for x in s.of("button-primary")).most_common(1)[0][0]], "colour", len(fills), (1, 1), "colours"))
    return out


# ---- XCON-3 --------------------------------------------------------------------------------------------------
def _sizes(s): return [e.ink.size for e in s.texts() if e.ink.size > 0]


def facts_xcon_3(s):
    out = []
    best = None
    for kind, es in _roles(s).items():
        n = len({_look(e) for e in es})
        if n > 1 and (best is None or n > best[0]): best = (n, kind, es)
    if best:
        n, kind, es = best
        lt, ok = _check("XCON-3", "xconComponentVariantsMax", "max", n)
        usual = Counter(_look(e) for e in es).most_common(1)[0][0]
        out.append(_fact("%s has %d variants on this screen" % (kind.replace("-", " ").title(), n), lt, ok, [e.id for e in es if _look(e) != usual], "kind", n, _want("XCON-3", "xconComponentVariantsMax", "max"), "variants"))
    sizes = sorted({round(v, 1) for v in _sizes(s)})
    steps = [(b / a - 1, a, b) for a, b in zip(sizes, sizes[1:]) if b - a > 1.0]       # a step of 1 px or less is measuring noise
    if len(sizes) >= 2 and steps:
        d, a, b = min(steps)
        lt, ok = _check("XCON-3", "typoStepMinApp", "min", 100 * d, "%")
        near = [e.id for e in s.texts() if e.ink.size in (a, b)]
        out.append(_fact("%d type sizes; closest two, %s and %s px, differ by %d%%" % (len(sizes), _n(a), _n(b), round(100 * d)), lt, ok, near, "size", round(100 * d), _want("XCON-3", "typoStepMinApp", "min"), "%"))
    gaps = _near_colours(s)
    if gaps:
        out.append(_fact("%d pair%s of near-twin colours do one job" % (len(gaps), "" if len(gaps) == 1 else "s"), "", None, [x for g in gaps for x in g[2]], "colour", len(gaps), None, "pairs"))
    return out


def _rgb(c):
    c = (c or "").lstrip("#")
    if len(c) == 3: c = "".join(ch * 2 for ch in c)
    try: return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError: return None


def _near_colours(s):
    """Pairs of fills on elements of one kind that differ by a few steps of one channel, but are not equal."""
    out = []
    for kind, es in _roles(s).items():
        fills = {}
        for e in es:
            if _rgb(e.fill): fills.setdefault(e.fill.lower(), []).append(e.id)
        names = sorted(fills)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                d = max(abs(x - y) for x, y in zip(_rgb(a), _rgb(b)))
                if 0 < d <= 12: out.append((kind, (a, b), fills[a] + fills[b]))
    return out


# ---- XCON-5 --------------------------------------------------------------------------------------------------
def facts_xcon_5(s):
    out = []
    for kind, es in _roles(s).items():
        rs = sorted({e.radius for e in es if e.radius is not None})
        near = [(a, b) for a, b in zip(rs, rs[1:]) if PX < b - a <= 4]
        if near:
            a, b = near[0]
            out.append(_fact("%s corners at %s and %s px: nearly the same, not equal" % (kind.replace("-", " ").title(), _n(a), _n(b)), "equal or clearly different", False,
                             [e.id for e in es if e.radius == (b if sum(1 for x in es if x.radius == b) <= sum(1 for x in es if x.radius == a) else a)], "radius", _n(b), (a, a), "px"))
    for kind, pair, ids in _near_colours(s):
        out.append(_fact("%s grounds %s and %s: nearly the same, not equal" % (kind.replace("-", " ").title(), pair[0], pair[1]), "equal or clearly different", False, ids, "fill", pair[1], (pair[0], pair[0]), ""))
    return out[:4]


# ---- XCON-6 --------------------------------------------------------------------------------------------------
def facts_xcon_6(s):
    acts = [e for e in s.elements if e.kind in ("button-primary",) and e.text]
    words = []
    for e in acts:
        t = e.text.strip()
        if t.lower() not in [w.lower() for w in words]: words.append(t)
    if len(acts) < 2: return []
    return [_fact("%d main buttons say %d different things: %s" % (len(acts), len(words), ", ".join('"%s"' % w for w in words[:3])), "one wording for one action", len(words) == 1, [e.id for e in acts if e.text.strip().lower() != Counter(x.text.strip().lower() for x in acts).most_common(1)[0][0]], "words", len(words), (1, 1), "wordings")]


# ---- XCON-7 --------------------------------------------------------------------------------------------------
def facts_xcon_7(s):
    out = []
    for b in s.of("top-bar"):
        items = [e for e in s.children(b.id) if e.kind in ("icon-button", "button", "button-primary", "link", "avatar", "search-field", "search", "select", "badge")] or \
                [e for e in s.inside(b.id) if e.kind in ("icon-button", "button", "button-primary", "link", "avatar", "badge")]
        lt, ok = _check("XCON-7", "xconUtilityItems", "max", len(items))
        out.append(_fact("The top bar holds %s" % _pl(len(items), "utility", "utilities"), lt, ok, _ids(items[int(_hi(_lim("XCON-7", "xconUtilityItems")) or len(items)):]), "count", len(items), _want("XCON-7", "xconUtilityItems", "max"), "items"))
    return out


# ---- XCON-8 --------------------------------------------------------------------------------------------------
DATES = (("year-month-day", r"\b\d{4}-\d{1,2}-\d{1,2}\b"), ("day/month/year", r"\b\d{1,2}/\d{1,2}/\d{2,4}\b"), ("month name and day", r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2}\b"),
         ("day and month name", r"\b\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\b"), ("day.month.year", r"\b\d{1,2}\.\d{1,2}\.\d{2,4}\b"))
MONEY = (("symbol before", r"[$€£]\s?\d"), ("symbol after", r"\d\s?[$€£]"), ("code after", r"\d\s?(?:USD|EUR|GBP)\b"), ("code before", r"\b(?:USD|EUR|GBP)\s?\d"))


def _formats(s, table):
    found = defaultdict(list)
    for e in s.elements:
        for name, rx in table:
            if e.text and re.search(rx, e.text): found[name].append(e.id)
    return found


def facts_xcon_8(s):
    out = []
    for label, table in (("dates", DATES), ("amounts", MONEY)):
        f = _formats(s, table)
        if f:
            lt, ok = _check("XCON-8", "xconFormatsPerDatum", "max", len(f))
            out.append(_fact("%d format%s of %s: %s" % (len(f), "" if len(f) == 1 else "s", label, ", ".join(sorted(f))), lt, ok, [i for k, v in f.items() if k != max(f, key=lambda q: len(f[q])) for i in v], "words", len(f), _want("XCON-8", "xconFormatsPerDatum", "max"), "formats"))
    return out


RULES = {
    "XCON-1": {"seen": "still", "about": ROLES,
               "ask": [_q("alike", "Are elements with the same role drawn alike on this screen?",
                          "Buttons, tags, fields and cards of one role share one ground, edge, corner and shadow, apart from a chosen or disabled state.",
                          "Elements of one role differ in ground, edge or corner for no state reason, so a difference of look says nothing.")],
               "facts": facts_xcon_1, "fix": "Draw {at} like the others of their role", "kept": "One role, one look"},
    "XCON-2": {"seen": "still", "about": CORNERED + ("button-primary",),
               "ask": [_q("corners", "Do the cards, buttons and fields share one corner style, all square or all rounded?",
                          "One corner convention runs through the interface, with one accent for main actions.",
                          "Square and rounded corners are mixed, or main buttons come in several colours.")],
               "facts": facts_xcon_2, "fix": "Use one corner radius for {at}", "kept": "One corner style, one accent"},
    "XCON-3": {"seen": "still", "about": (),
               "ask": [_q("scale", "Do the sizes, corners and colours of the screen come from a small set of steps?",
                          "Spacing, corners, type sizes and colours repeat a few set values, so the controls look like siblings.",
                          "One styled component stands beside a default-looking one, or sizes and colours come as near-twins."),
                       _q("variants", "Does each component keep few variants, each with its own job?",
                          "A component such as the button has a few variants, and each does a job that no other does.",
                          "A component comes in many variants, several of them near twins.")],
               "facts": facts_xcon_3, "fix": "Merge the near twins among {at}", "kept": "Few steps repeat across the screen"},
    "XCON-4": {"seen": "needs the written reason for divergences", "about": (), "ask": [], "facts": None, "fix": "Write the reason for each divergence", "kept": "Each divergence has its reason"},
    "XCON-5": {"seen": "still", "about": CORNERED,
               "ask": [_q("near", "Is every component either equal to the system or clearly different, with nothing almost the same?",
                          "Components match the system exactly, or differ so plainly that nobody takes them for the standard.",
                          "A component almost matches: the same colours and spacing but a slightly different corner or shadow.")],
               "facts": facts_xcon_5, "fix": "Make {at} equal to the system or clearly different", "kept": "Nothing is almost the same"},
    "XCON-6": {"seen": "still", "about": ("button-primary", "button", "link"),
               "ask": [_q("wording", "Do buttons that do the same job on this screen carry the same words?",
                          "One action keeps one wording wherever it appears on the screen.",
                          "The same action is called by different words, such as Get started, Start free and Try it.")],
               "facts": facts_xcon_6, "fix": "Use one wording for {at}", "kept": "One action keeps one wording"},
    "XCON-7": {"seen": "still", "about": ("top-bar",),
               "ask": [_q("utilities", "Does the top bar hold a few utilities, with the rest behind an account or More entry?",
                          "The top bar holds a small set of utilities, the rest tucked behind one entry.",
                          "The top bar is crowded with utilities.")],
               "facts": facts_xcon_7, "fix": "Cut the extra items from the top bar", "kept": "The top bar keeps few utilities"},
    "XCON-8": {"seen": "still", "about": ("dialog", "panel", "popover", "menu", "record-header"),
               "ask": [_q("format", "Does each kind of date and amount use one format across this screen?",
                          "Every date reads in one format, and every amount in one format.",
                          "The same kind of date or amount is written in more than one way."),
                       _q("depth", "Is a deeper part here, such as a panel or dialog, drawn with the care of the main page?",
                          "The panel or dialog uses the same type, spacing and states, with real content.",
                          "The deeper surface looks default-styled or unfinished next to the main page.")],
               "facts": facts_xcon_8, "fix": "Write {at} in one format", "kept": "One format for each datum"},
    "XCON-9": {"seen": "needs the sibling screens and change record", "about": (), "ask": [], "facts": None, "fix": "Start the new surface from the sibling screens", "kept": "New surfaces start from the household style"},
}


TEXT = {
    ("XCON-1", "alike"): ("Draw the same role the same way", "Elements that look unlike the others of their kind: {at}.", "Elements with one job are drawn in different ways.",
                          "Give {at} the same fill, edge, corner and shadow as the rest.", "Each kind of element has one look", "When two buttons for one job differ, people wonder if they do different things."),
    ("XCON-2", "corners"): ("Use one corner style", "Corners are mixed: {n} elements differ from the rest.", "Square and rounded corners are mixed, or main buttons differ in colour.",
                            "Give {at} the corner of the others, and one colour to every main button.", "One corner style and one accent", "A mix of corners and colours makes each screen feel like a different product."),
    ("XCON-3", "scale"): ("Merge near-twin sizes", "Two text sizes differ by only {now}.", "Sizes, corners or colours are near twins.",
                          "Use one size for both, and apply it to {at}.", "Sizes and colours repeat a few steps", "Near twins look like mistakes and make the screen look patched together."),
    ("XCON-3", "variants"): ("Cut the extra variants", "A component comes in {now} looks. {n} elements differ from the usual one.", "A component comes in many looks.",
                             "Keep {want} looks for it. Redraw {at} as one of them.", "Each component keeps few looks", "Many looks for one component make people unsure which one does what."),
    ("XCON-5", "near"): ("Make it equal or clearly different", "{n} elements are almost equal to the rest: {now}.", "A component almost matches the rest but differs a little.",
                         "Set {at} to match the rest exactly, or make it plainly different.", "Nothing is almost the same", "A small mismatch feels wrong, and people cannot say why."),
    ("XCON-6", "wording"): ("Use one wording for one action", "The same action has {now} different wordings. {n} buttons differ.", "One action is called by different words on this screen.",
                            "Give {at} the wording of the rest.", "One action has one wording", "Different words for one action make people think they lead to different places."),
    ("XCON-7", "utilities"): ("Cut the extra top bar items", "The top bar holds {now} utilities. {n} too many.", "The top bar holds too many utilities.",
                              "Keep {want} in the bar. Put {at} behind an account or More entry.", "The top bar holds {want} items or fewer", "A crowded bar hides the item people look for."),
    ("XCON-8", "format"): ("Write each date and amount one way", "A kind of date or amount appears in {now} formats. {n} differ from the usual one.", "The same kind of date or amount is written in different ways.",
                           "Write {at} in the format of the others.", "Each date and amount has one format", "Dates in three formats make people stop and read twice."),
    ("XCON-8", "depth"): ("Finish the deep screen", "A panel or dialog looks unfinished beside the main page.", "A deeper screen looks default styled beside the main page.",
                          "Use the type, spacing and states of the main page in the panel or dialog.", "The deep screen matches the main page", "A rough panel makes the whole product feel unfinished."),
}

SAY = {
    "XCON-1": "Elements with the same job look the same everywhere.",
    "XCON-2": "One corner style and one accent colour run through every screen.",
    "XCON-3": "Controls come in a few sizes, corners and colours, and these repeat.",
    "XCON-5": "A component is either equal to the others or clearly different, never almost the same.",
    "XCON-6": "One action keeps one wording wherever it appears.",
    "XCON-7": "The top bar holds a few items, and the rest wait behind one entry.",
    "XCON-8": "Each kind of date and amount has one format, and a deep screen is finished too.",
}
_merge(RULES, TEXT, SAY)

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'XCON-4': 'Follow your own way unless there is a real reason, and write the reason down.',
    'XCON-9': 'Anything new is built from parts you already have, after looking at the neighbouring screens.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('XCON-8', 'depth')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False

for _sid, _skey in [('XCON-1', 'alike'), ('XCON-5', 'near'), ('XCON-6', 'wording'), ('XCON-8', 'format'), ('XCON-2', 'corners')]:  # the usual value of the others is not named by the fact: only possible
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
