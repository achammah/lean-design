"""Subject: gestalt-grouping. Code measures the gaps, looks and boxes; the decision model says what reads as one group."""
from collections import Counter

from .spacing import CONTAINERS, chain_gaps, kids, label_float, overlap, stacks
from .typography import A, TOL, at_least, at_most, cluster_by, clusters, fact, fmt, hls, limit, texts, tone_eq, worst_first

CONTROL_KINDS = ("input", "select", "switch", "checkbox", "radio", "button", "button-primary", "search", "slider", "textarea")


# ---------------------------------------------------------------- GEST-1
def facts_gest_1(s):
    out = []
    least = limit("GEST-1", "gestGroupGapRatioPass", 1.5, "lo")
    worst = None
    for chain in stacks(s):
        if len({e.kind for e in chain}) < 2:
            continue
        g = chain_gaps(chain)
        lo, hi = min(g), max(g)
        if lo > 0 and (worst is None or hi / lo < worst[0]):
            worst = (hi / lo, lo, hi, chain)
    if worst:
        r, lo, hi, chain = worst
        out.append(fact("Gap between groups to gap inside a group: %s to 1 (%s and %s px)" % (fmt(r), fmt(hi), fmt(lo)),
                        at_least(least, "to 1"), r >= least - 0.05, [e.id for e in chain], "gap", round(r, 1),
                        (least, None), "to 1"))
    n, lab = label_float(s)
    if n:
        out.append(fact("Labels as near the item above as the one they name: %d of %d" % (len(lab), n), "none", not lab,
                        worst_first(lab, True), "gap", len(lab), (None, 0), "labels"))
    return out


# ---------------------------------------------------------------- GEST-2
def treatment(e):
    return (e.fill, e.border, round(e.radius or 0), round(e.h / 4), e.ink.weight if e.ink else 0)


def facts_gest_2(s):
    out = []
    mixed = []
    for kind in ("button", "button-primary", "tag", "tab", "link", "icon-button"):
        L = [e for e in s.of(kind) if e.level != "organism"]
        if len(L) < 2:
            continue
        groups = cluster_by(L, lambda a, b: tone_eq(a.fill, b.fill) and tone_eq(a.border, b.border) and abs((a.radius or 0) - (b.radius or 0)) <= 2)
        if len(groups) > 1:
            mixed.append((kind, len(groups), [e for g in groups[1:] for e in g]))
    if s.of("button", "button-primary", "tag", "tab", "link", "icon-button"):
        out.append(fact("Kinds of control drawn in more than one way: %d" % len(mixed)
                        + ((" (" + mixed[0][0] + ": " + str(mixed[0][1]) + " looks)") if mixed else ""), "none", not mixed,
                        [e.id for _, _, M in mixed for e in M], "fill", len(mixed), (None, 0), "kinds"))
    most = limit("GEST-2", "gestHueCountPass", 7, "hi")
    cols = [e.fill for e in s.elements if e.fill] + [e.ink.colour for e in texts(s) if e.ink.colour]
    hues = []
    for c in cols:
        v = hls(c)
        if v and v[2] >= 0.25 and 0.15 <= v[1] <= 0.85:
            hues.append(v[0] * 360)
    if hues:
        bins = clusters(hues, 20)
        out.append(fact("Hues in use: %d" % len(bins), at_most(most, "hues"), len(bins) <= most, [], "colour", len(bins), (None, most), "hues"))
    return out


# ---------------------------------------------------------------- GEST-3
def facts_gest_3(s):
    boxes = [e for e in s.elements if e.kind in CONTAINERS + ("form",) and (e.border or e.fill) and e.level != "atom"]
    if not boxes:
        return []
    mixed = []
    for b in boxes:
        ctl = {e.kind for e in s.inside(b.id) if e.kind in CONTROL_KINDS}
        if len(ctl) >= 3:
            mixed.append((len(ctl), b))
    return [fact("Boxes drawn: %d, of which %d hold 3 or more kinds of control" % (len(boxes), len(mixed)), "", None,
                 worst_first(mixed, True) or [b.id for b in boxes], "kind", len(mixed), None, "boxes")]


# ---------------------------------------------------------------- GEST-4
def facts_gest_4(s):
    near = limit("GEST-4", "missMost", 8, "hi")
    T = [e for e in s.elements if e.level == "atom" and e.text and e.w > 0]
    by = {}
    for e in T:
        by.setdefault(e.parent, []).append(e)
    miss = []
    for P, L in by.items():
        if len(L) < 3:
            continue
        common = Counter(round(e.box[0]) for e in L).most_common(1)[0][0]
        miss += [(abs(e.box[0] - common), e) for e in L if 2 * TOL <= abs(e.box[0] - common) <= near]
    if not by:
        return []
    return [fact("Left edges that miss a shared line by %s to %s px: %d" % (fmt(2 * TOL), fmt(near), len(miss)), "none", not miss,
                 worst_first(miss, True), "edge", len(miss), (None, 0), "texts")]


# ---------------------------------------------------------------- GEST-5
def facts_gest_5(s):
    from .typography import ancestors
    out = []
    if not s.elements:
        return []
    both = [e for e in s.elements if e.border and e.fill and e.level != "atom" and e.kind in CONTAINERS]
    out.append(fact("Boxes with both a border and a ground of their own: %d" % len(both), "none", not both, [e.id for e in both],
                    "border", len(both), (None, 0), "boxes"))
    cards = s.of("card", "pricing-card")
    inner = [e for e in cards if any(a.kind in ("card", "pricing-card") for a in ancestors(s, e))]
    out.append(fact("Cards inside another card: %d" % len(inner), "none", not inner, [e.id for e in inner], "remove", len(inner), (None, 0), "cards"))
    bordered = [e for e in cards + s.of("panel") if e.border]
    edges = cluster_by([e.border for e in bordered], tone_eq)
    odd_edge = [e for e in bordered if not tone_eq(e.border, edges[0][0])] if edges else []
    if edges:
        most = limit("GEST-5", "edgeValuesMost", 1, "hi")
        out.append(fact("Different card borders in use: %d" % len(edges), at_most(most, "value"), len(edges) <= most,
                        [e.id for e in odd_edge], "border", len(edges), (None, most), "values"))
    runs = []
    for like, L in s.sets().items():
        if len(L) >= limit("GEST-5", "gestChunkGroupMinItems", 5, "lo"):
            L = sorted(L, key=lambda e: e.box[1])
            g = [b.box[1] - a.box[3] for a, b in zip(L, L[1:])]
            div = [e for e in s.elements if e.kind == "divider" and L[0].box[1] <= e.box[1] <= L[-1].box[3]]
            if g and max(g) - min(g) <= TOL and not div and not any(e.border for e in L):
                runs.append(L)
    if runs:
        out.append(fact("Runs of 5 or more alike items with equal gaps and no divider or heading: %d" % len(runs), "", None,
                        [e.id for e in runs[0]], "gap", len(runs), None, "runs"))
    return out


# ---------------------------------------------------------------- GEST-6
def facts_gest_6(s):
    least = limit("GEST-6", "gestNavGroupingMinItems", 8, "lo")
    out = []
    for m in s.of("side-nav", "menu", "bottom-nav", "tree", "list"):
        inside = s.inside(m.id)
        items = [e for e in inside if e.kind in ("list-item", "tab", "link", "segment") and e.level != "organism"]
        if len(items) < least:
            continue
        heads = [e for e in inside if e.kind in ("title", "eyebrow", "section-header")]
        divs = [e for e in inside if e.kind == "divider"]
        out.append(fact("Menu of %d items: %d group headings, %d dividers" % (len(items), len(heads), len(divs)),
                        "a heading or divider between groups", bool(heads or divs), [m.id], "add", len(heads) + len(divs), (1, None), "marks"))
    return out


RULES = {
    "GEST-1": {
        "seen": "still", "about": (), "say": "Things that belong together stand closer to each other than to anything else.",
        "ask": [
            A("near", "Is each label nearer to what it names than to anything else?", "Labels sit close to their own field.",
              "A label is as near the next field as its own.", "Move labels closer to what they name",
              "At {at}, the label stands as near the item above as the field it names.", "A label is as near the next field as its own.",
              "Add space above {at} and keep it close to its own field.", "Each label sits by what it names",
              "A label between two fields leaves people unsure which one it names.", ("Labels as near",)),
            A("gaps", "Is the gap between groups clearly larger than the gap inside a group?", "Group boundaries read from the gaps alone.",
              "Gaps are equal, so groups blur together.", "Make gaps between groups larger",
              "Space between groups against space inside them is {now} at {at}. It needs {want}.", "Gaps are equal, so groups blur together.",
              "Increase the space between the groups at {at}, or reduce the space inside them.", "Groups are clearly apart",
              "When gaps are equal, people cannot see which things belong together.", ("Gap between groups",))],
        "facts": facts_gest_1, "fix": "Set the gap between groups of {at} to {want}", "kept": "Nearness shows what belongs together"},
    "GEST-2": {
        "seen": "still", "about": (), "say": "Things with the same job look the same, and things with different jobs look different.",
        "ask": [
            A("alike", "Do controls with the same job look alike, and controls with different jobs look different?", "One job, one look.",
              "The same job has two looks, or two jobs look the same.", "Give one job one look",
              "At {at}, the control looks different from others of its kind.", "The same job has two looks on the screen.",
              "Give {at} the same fill, outline and corners as the other controls of their kind.", "One job has one look",
              "Two looks for one job suggest a difference that does not exist.", ("Kinds of control drawn",)),
            A("hues", "Does the screen use at most seven colours to tell categories apart?", "A few colours tell categories apart.",
              "Many colours are used to tell categories apart.", "Cut the number of category colours",
              "{now} are in use.", "Many colours are used to tell categories apart.",
              "Cut the colours to {want}, or join categories that need no colour of their own.", "A few colours, each with a meaning",
              "With many colours, people stop telling them apart."  , ("Hues in use",)),
            A("grey", "If the colour were taken away, would each group and state still be told apart?", "A second cue (icon, shape or word) backs each colour.",
              "Colour alone tells states apart.", "Back each colour with an icon or a word",
              "Colour alone tells states apart.", "Colour alone tells states apart.",
              "Add an icon or a word next to each colour state, so it reads in grey.", "Each state has a second cue",
              "People who cannot tell colours apart miss the state.")],
        "facts": facts_gest_2, "fix": "Give {at} one look for one job", "kept": "One job has one look"},
    "GEST-3": {
        "seen": "still", "about": ("card", "panel", "form", "dialog", "list-item"), "say": "A box holds only things that belong together, and things that belong together share a box.",
        "ask": [
            A("boxes", "Does every drawn box hold only things that belong together?", "Each box holds one family of things.",
              "A box wraps unrelated things, claiming a link that is not there.", "Split boxes that mix unrelated things",
              "At {at}, one box holds many kinds of control that may not belong together.", "A box wraps unrelated things.",
              "Split {at} into one box for each job.", "Each box holds one job", "A box around unrelated things says they belong together.",
              ("Boxes drawn",)),
            A("joined", "Are controls that belong together inside one box or joined by a line?", "Related controls share a box or a line.",
              "Related controls are scattered with no common box.", "Group related controls in a box",
              "Related controls are scattered with no common box.", "Related controls are scattered with no common box.",
              "Put the controls that belong together into one box, or join them with a line.", "Related controls share a box",
              "Scattered controls leave people guessing what goes with what.")],
        "facts": facts_gest_3, "fix": "Split the box {at} by job", "kept": "Boxes hold related things only"},
    "GEST-4": {
        "seen": "still", "about": (), "say": "Edges line up along one clear line, and a picture looks or points into the content.",
        "ask": [
            A("line", "Do related items share one left edge, with no small offsets?", "Related items share one edge.",
              "Small offsets break the line.", "Align items to one left edge",
              "At {at}, the left edge misses the shared line by a few pixels.", "Small offsets break the left edge.",
              "Move {at} to the shared left edge.", "Related items share one left edge",
              "A few pixels off the line look careless and break the eye's path.", ("Left edges that miss",)),
            A("gaze", "Does a person or an arrow in a picture look or point into the content?", "The look or motion leads into the page.",
              "The look or motion leads off the edge of the picture.", "Turn the picture toward the content",
              "A person in the picture looks away from the content.", "A person in the picture looks away from the content.",
              "Flip the picture or pick another, so the person looks toward the content.", "The picture looks into the content",
              "People follow a gaze, and one that leaves the page takes the eye with it.")],
        "facts": facts_gest_4, "fix": "Align the left edge of {at}", "kept": "Edges form one clear line"},
    "GEST-5": {
        "seen": "still", "about": (), "say": "Groups are set apart by the lightest cue that works: space, a line, then a box.",
        "ask": [
            A("light", "Is each group set apart by one cue, not a border and a fill together?", "One cue separates each group.",
              "A box has both a border and a ground of its own.", "Use one cue per box",
              "At {at}, the box has both a border and a ground of its own.", "A box has both a border and a ground of its own.",
              "Remove the border of {at}, or its ground. Keep one.", "One cue separates each group",
              "Stacked borders and fills make a screen look busy.", ("Boxes with both a border",)),
            A("cards", "Is there no card inside another card?", "No card sits inside another.", "A card sits inside another card.",
              "Remove cards inside cards", "At {at}, a card sits inside another card.", "A card sits inside another card.",
              "Remove the inner box of {at}, or merge it into the outer card.", "No card sits inside another",
              "Boxes inside boxes add lines and make the screen harder to read."  , ("Cards inside another card",)),
            A("edge", "Do all cards use the same border?", "Every card has the same border.", "Cards have different borders.",
              "Give all cards the same border", "At {at}, the border differs from the other cards.", "Cards have different borders.",
              "Give {at} the same border as the other cards.", "All cards share one border", "Different borders on cards look unplanned.",
              ("Different card borders",)),
            A("long", "Does a run of five items or more have a heading, divider or larger gap?", "Long runs are split into labelled chunks.",
              "A long run of items has no grouping cue.", "Split long runs into groups",
              "A long run of alike items has no heading, divider or larger gap.", "A long run of items has no grouping cue.",
              "Split the run into groups with a heading, a divider or a larger gap.", "Long runs are split into groups",
              "A long unbroken run is tiring to scan.", ("Runs of 5",))],
        "facts": facts_gest_5, "fix": "Remove the extra box of {at}", "kept": "The lightest cue groups"},
    "GEST-6": {
        "seen": "still", "about": ("side-nav", "menu", "bottom-nav", "tree", "list"), "say": "A long menu is split into labelled groups.",
        "ask": [A("groups", "Is a long menu split into labelled groups with a divider or a gap between them?", "Many entries sit in labelled groups.",
                  "A long run of entries has no labels or breaks.", "Split long menus into labelled groups",
                  "At {at}, the menu lists many items with no group headings or dividers.", "A long run of entries has no labels or breaks.",
                  "Split {at} into labelled groups, with a divider or a gap between them.", "Long menus are split into labelled groups",
                  "A long flat list makes people read every line to find one item.", ("Menu of",))],
        "facts": facts_gest_6, "fix": "Split the menu {at} into labelled groups", "kept": "Long menus are grouped"},
    "GEST-7": {
        "seen": "still", "about": (), "say": "Every element is straight, except at most one that tilts on purpose.",
        "ask": [A("straight", "Is every element upright and level, apart from at most one that tilts on purpose?", "Everything is straight except one deliberate accent.",
                  "An element is tilted for no reason and draws the eye.", "Straighten tilted elements",
                  "At {at}, the element is tilted and draws the eye for no reason.", "An element is tilted and draws the eye for no reason.",
                  "Set the rotation of {at} to zero.", "Everything is straight but one accent", "A tilted element grabs the eye before the content does.")],
        "facts": None, "fix": "Straighten {at}", "kept": "Everything is level but one accent"},
}

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('GEST-2', 'grey'), ('GEST-3', 'joined'), ('GEST-4', 'gaze'), ('GEST-5', 'long')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
