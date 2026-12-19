"""Subject: depth-shadow-light. The tagged screen holds a shadow as yes or no, so the figures are counts and lightness steps.
Shadow values, alphas and light direction are read by the decision model from the picture."""
from collections import Counter

from .spacing import CONTAINERS, overlap
from .typography import A, TOL, ancestors, at_most, contains, fact, fmt, lightness, limit, texts, tone_eq

FLOATING = ("dialog", "popover", "menu", "tooltip")
RAISED = ("button", "button-primary", "card", "pricing-card", "stat", "panel")


def ground_of(s, e):
    """The colour a box stands on: the nearest filled ancestor, else the ground behind the page text."""
    for a in ancestors(s, e):
        if a.fill:
            return a.fill
    g = Counter(t.ink.ground for t in texts(s) if t.ink.ground and not any(a.fill for a in ancestors(s, t)))
    return g.most_common(1)[0][0] if g else ""


def floating(s, e):
    """A layer that floats: a dialog, a popover, a tooltip, or a menu that lies over other parts of the screen."""
    if e.kind in ("dialog", "popover", "tooltip"):
        return True
    if e.kind != "menu":
        return False
    area = max(e.w * e.h, 1)
    own = {a.id for a in ancestors(s, e)}
    for o in s.elements:
        if o is e or o.id in own or o.id.startswith(e.id + ".") or e.id.startswith(o.id + "."):
            continue
        w = overlap(e.box[0], e.box[2], o.box[0], o.box[2])
        h = overlap(e.box[1], e.box[3], o.box[1], o.box[3])
        if contains(o.box, e.box, 4) or contains(e.box, o.box, 4):
            continue                                        # a holder or a part of the menu itself, not a thing it lies over
        if w > 0 and h > 0 and w * h > 0.2 * area and o.level != "atom":
            return True
    return False


# ---------------------------------------------------------------- DEPTH-1
def facts_depth_1(s):
    out = []
    for names, label in ((("button", "button-primary"), "Buttons"), (("card", "pricing-card", "stat", "panel"), "Cards and panels")):
        L = [e for e in s.elements if e.kind in names]
        if L:
            n = sum(1 for e in L if e.shadow)
            out.append(fact("%s with a shadow: %d of %d" % (label, n, len(L)), "", None, [e.id for e in L if e.shadow] or [e.id for e in L],
                            "shadow", n, None, "boxes"))
    mixed = []
    for kind in {e.kind for e in s.elements if e.kind in RAISED}:
        L = [e for e in s.elements if e.kind == kind]
        if len(L) > 1 and 0 < sum(1 for e in L if e.shadow) < len(L):
            mixed.append((kind, L))
    if mixed:
        have = lambda L: sum(1 for e in L if e.shadow) * 2 >= len(L)
        out.append(fact("Kinds where some members have a shadow and some none: %d (%s)" % (len(mixed), mixed[0][0]), "none", False,
                        [e.id for _, L in mixed for e in L if bool(e.shadow) != have(L)], "shadow", len(mixed), (None, 0), "kinds"))
    return out


# ---------------------------------------------------------------- DEPTH-2
def facts_depth_2(s):
    out = []
    F = [e for e in s.elements if floating(s, e)]
    if F:
        bare = [e for e in F if not e.shadow]
        out.append(fact("Floating layers without a shadow: %d of %d" % (len(bare), len(F)), "none", not bare, [e.id for e in bare] or [e.id for e in F],
                        "shadow", len(bare), (None, 0), "layers"))
    R = [e for e in s.elements if e.kind in ("button", "button-primary", "card", "pricing-card") and e.shadow]
    if R and F:
        out.append(fact("Buttons and cards at rest with a shadow: %d, floating layers with one: %d" % (len(R), sum(1 for e in F if e.shadow)),
                        "", None, [e.id for e in R], "shadow", len(R), None, "boxes"))
    return out


# ---------------------------------------------------------------- DEPTH-3
def edge_kinds(s, e):
    g = ground_of(s, e)
    ks = []
    if e.border:
        ks.append("border")
    if e.shadow:
        ks.append("shadow")
    if e.fill and (not g or abs((lightness(e.fill) or 0) - (lightness(g) or 0)) > 0.01):
        ks.append("step")
    return ks


def facts_depth_3(s):
    C = [e for e in s.elements if e.kind in ("card", "panel", "pricing-card", "stat", "alert") and e.level != "atom"]
    out = []
    if C:
        flush = [e for e in C if not edge_kinds(s, e)]
        out.append(fact("Boxes with no border, no shadow and no lightness step: %d of %d" % (len(flush), len(C)), "none", not flush,
                        [e.id for e in flush], "border", len(flush), (None, 0), "boxes"))
        two = [e for e in C if e.border and e.shadow]
        out.append(fact("Boxes with a border under a shadow: %d" % len(two), "none", not two, [e.id for e in two], "shadow", len(two), (None, 0), "boxes"))
        used = Counter(k for e in C for k in edge_kinds(s, e))
        most = limit("DEPTH-3", "edgeKindsMost", 1, "hi")
        mainly = used.most_common(1)[0][0] if used else ""
        out.append(fact("Kinds of card edge in use: %d (%s)" % (len(used), ", ".join(sorted(used)) or "none"), at_most(most, "kind"),
                        len(used) <= most, [e.id for e in C if edge_kinds(s, e) and edge_kinds(s, e) != [mainly]], "border", len(used), (None, most), "kinds"))
    rings = []
    for g in s.of("avatar-group"):
        A = [e for e in s.inside(g.id) if e.kind == "avatar"]
        for i, a in enumerate(A):
            for b in A[i + 1:]:
                if overlap(a.box[0], a.box[2], b.box[0], b.box[2]) > 0 and overlap(a.box[1], a.box[3], b.box[1], b.box[3]) > 0:
                    rings += [x for x in (a, b) if not x.border]
    if s.of("avatar-group"):
        out.append(fact("Overlapping avatars with no ring in the ground colour: %d" % len({e.id for e in rings}), "none", not rings,
                        list(dict.fromkeys(e.id for e in rings)), "border", len({e.id for e in rings}), (None, 0), "avatars"))
    return out


# ---------------------------------------------------------------- DEPTH-4
def look(s, e):
    i = e.ink or next((x.ink for x in s.inside(e.id) if x.ink and x.text), None)
    return (e.fill, e.border, e.shadow, i.weight if i else 0, e.state)


def facts_depth_4(s):
    classes = {"button": s.of("button", "button-primary"), "input": s.of("input", "select", "textarea", "search"),
               "disabled": [e for e in s.elements if e.state == "disabled" and e.level != "organism"]}
    plain = [e for e in texts(s, "label", "title", "body")]
    if plain:
        classes["plain text"] = plain[:1]
    sig = {k: look(s, v[0]) for k, v in classes.items() if v}
    if len(sig) < 2:
        return []
    names = sorted(sig)
    alike = lambda p, q: tone_eq(p[0], q[0]) and tone_eq(p[1], q[1]) and p[2:] == q[2:]
    same = [(a, b) for i, a in enumerate(names) for b in names[i + 1:] if alike(sig[a], sig[b])]
    return [fact("Control classes that look identical: %d of %d pairs%s" % (len(same), len(names) * (len(names) - 1) // 2,
                                                                         (" (" + same[0][0] + " and " + same[0][1] + ")") if same else ""),
                 "none", not same, [classes[x][0].id for p in same for x in p] or [classes[n][0].id for n in names], "fill", len(same),
                 (None, 0), "pairs")]


# ---------------------------------------------------------------- DEPTH-5
def facts_depth_5(s):
    F = [e for e in s.elements if floating(s, e) and not any(floating(s, a) for a in ancestors(s, e))]
    if not F:
        return []
    out = []
    bare = [e for e in F if not e.shadow]
    out.append(fact("Floating layers with a shadow: %d of %d" % (len(F) - len(bare), len(F)), "every layer carries one", not bare,
                    [e.id for e in bare] or [e.id for e in F], "shadow", len(bare), (None, 0), "layers"))
    big = [e for e in F if e.kind in ("dialog", "popover", "menu")]
    most = limit("DEPTH-5", "openMost", 1, "hi")
    out.append(fact("Floating layers open at once: %d" % len(big), at_most(most, "layer"), len(big) <= most, [e.id for e in big],
                    "remove", len(big), (None, most), "layers"))
    dlg = [e for e in F if e.kind == "dialog"]
    if dlg:
        scrim = [e for e in s.elements if (e.kind == "scrim" or (e.fill and e.w >= 0.95 * s.width and e.h >= 0.95 * s.height))
                 and e not in dlg]
        out.append(fact("Dialogs over a full-screen dim: %s" % ("yes" if scrim else "no"), "a dim behind a modal dialog", bool(scrim),
                        [e.id for e in scrim] or [e.id for e in dlg], "fill", len(scrim), (1, None), "dims"))
    return out


RULES = {
    "DEPTH-1": {
        "seen": "still", "about": (), "say": "Raised things are lit from the same side, and alike controls carry the same depth cue.",
        "ask": [
            A("light", "Is every raised or sunken element lit from the same side?", "One light from above over the whole screen.",
              "Two elements are lit from different sides, or one mixes both.", "Light every element from the top",
              "Some elements are lit from a different side.", "Some elements are lit from a different side.",
              "Put the light edge on top and the shadow below on every raised element.", "One light from above",
              "Mixed light directions look wrong, even if people cannot say why."),
            A("press", "Do alike controls carry the same shadow or edge?", "Each button of a kind shows the same cue.",
              "Some buttons of a kind have a shadow and others have none.", "Give alike controls one shadow",
              "At {at}, the control lacks the shadow that its kind has elsewhere.", "Some buttons of a kind have a shadow and others have none.",
              "Give {at} the same shadow as the others of its kind.", "Alike controls share one shadow",
              "A button without the cue of its siblings may not look pressable.", ("Kinds where some",))],
        "facts": facts_depth_1, "fix": "Light {at} from the top like the rest", "kept": "One light from above"},
    "DEPTH-2": {
        "seen": "still", "about": (), "say": "Bigger floating layers cast bigger, softer shadows than small things.",
        "ask": [
            A("grows", "Do floating layers such as menus and dialogs cast a bigger shadow than buttons and cards?", "Shadow size grows with how high a layer floats.",
              "A button and a dialog cast the same shadow, or the layer has none.", "Give floating layers a bigger shadow",
              "At {at}, the floating layer has no shadow.", "A floating layer has no shadow, or the same shadow as a button.",
              "Give {at} a larger, softer shadow than the buttons and cards.", "Higher layers cast bigger shadows",
              "A layer without a shadow looks stuck to the page."  , ("Floating layers without",)),
            A("soft", "Are the shadows soft and faint, with no heavy black edge?", "Shadows are light and diffuse.", "Shadows are dark and hard.",
              "Soften dark shadows", "Some shadows are dark and hard.", "Some shadows are dark and hard.",
              "Make the shadows wider, fainter and softer.", "Shadows are light and soft", "Hard dark shadows look heavy and old.")],
        "facts": facts_depth_2, "fix": "Give {at} a shadow that fits its height", "kept": "Shadows grow with height"},
    "DEPTH-3": {
        "seen": "still", "about": ("card", "panel", "pricing-card", "stat", "alert", "avatar-group"),
        "say": "Every box stands out from the page by one kind of edge; overlapping photos have rings.",
        "ask": [
            A("edge", "Does every card and panel stand out from the page?", "Each box is set apart from its ground.", "A box sits flush on the page with no cue at all.",
              "Set each box apart from the page", "At {at}, the box has no border, no shadow and no lightness step.", "A box sits flush on the page with no cue at all.",
              "Give {at} a thin border, or a ground a little lighter than the page.", "Every box stands out from the page",
              "A box with no edge blends into the page and its content floats loose.", ("Boxes with no border",)),
            A("one", "Do all cards use one kind of edge, never a border under a shadow?", "One kind of edge across the cards.",
              "Cards mix borders, shadows and fills, or have two edges at once.", "Use one kind of edge on cards",
              "At {at}, the box uses a different kind of edge from most cards.", "Cards mix borders, shadows and fills.",
              "Give {at} the same kind of edge as the other cards.", "All cards share one kind of edge", "Mixed edges make the cards look unrelated.",
              ("Kinds of card edge", "Boxes with a border under")),
            A("rings", "Do overlapping avatars or photos have a ring in the ground colour?", "Each overlapping circle keeps its own outline.",
              "Overlapping circles merge into one blob.", "Add rings to overlapping avatars",
              "At {at}, the picture overlaps another with no ring around it.", "Overlapping circles merge into one blob.",
              "Add a ring in the ground colour around {at}.", "Overlapping pictures keep their outline", "Without rings, neighbouring faces melt into one shape.",
              ("Overlapping avatars",))],
        "facts": facts_depth_3, "fix": "Give {at} one edge", "kept": "Every box has one clear edge"},
    "DEPTH-4": {
        "seen": "still", "about": (), "say": "Buttons, inputs, disabled items and plain text each look different from one another.",
        "ask": [
            A("classes", "Does each kind of control look different from the others?", "Each kind differs in fill, border, shadow or weight.",
              "Two kinds look identical, so one cannot be told from the other.", "Make each kind of control look different",
              "At {at}, the control looks the same as another kind of control.", "Two kinds of control look identical.",
              "Give {at} a fill, an outline or a weight that the other kind lacks.", "Each kind of control looks different",
              "If a button looks like text, people do not know they can press it.", ("Control classes",)),
            A("decor", "Is the screen free of glass, glow, gradient text and colour blobs that add nothing?", "Depth cues show a state or a level only.",
              "Glass, glow or gradient text is used as decoration.", "Remove decoration that adds nothing",
              "Glass, glow or gradient text decorates the screen.", "Glass, glow or gradient text decorates the screen.",
              "Remove the glass, glow and gradient text. Keep a depth cue only where it shows a state or a level.", "Only useful depth cues remain",
              "Decoration competes with the content and slows the screen down.")],
        "facts": facts_depth_4, "fix": "Make {at} look different from the other controls", "kept": "Each kind of control looks different"},
    "DEPTH-5": {
        "seen": "still", "about": ("dialog", "popover", "menu", "tooltip"),
        "say": "Floating layers sit clearly on top: biggest shadow, one at a time, a dim behind modals.",
        "ask": [
            A("top", "Does every floating layer read as on top, with a bigger shadow than the cards?", "Floating layers carry the biggest shadow.",
              "A popover has the same shadow as the content under it, or none.", "Lift floating layers above the page",
              "At {at}, the floating layer has no shadow.", "A floating layer has the same shadow as the content under it.",
              "Give {at} the largest shadow on the screen.", "Floating layers sit clearly on top",
              "A layer that looks flat merges with the page under it.", ("Floating layers with a shadow",)),
            A("alone", "Is only one floating layer open at a time?", "One layer is open.", "Two layers float together at the same height.",
              "Keep one floating layer open", "At {at}, the floating layers are open together.", "Two floating layers are open together.",
              "Close all but one of {at}.", "One floating layer at a time", "Two layers fight for the top and hide each other.",
              ("Floating layers open",)),
            A("dim", "Is a modal dialog set over one flat dim, and a side panel over none?", "A modal has a dim; a usable page is not dimmed.",
              "A modal has no dim, or a usable page is greyed out.", "Dim the page behind a modal",
              "At {at}, no dim stands behind the dialog.", "A modal has no dim, or a usable page is greyed out.",
              "Put one flat dark layer behind {at}, over the whole page.", "A modal sits over one flat dim",
              "Without a dim, people try to use the page behind the dialog.", ("Dialogs over a full-screen dim",))],
        "facts": facts_depth_5, "fix": "Lift {at} above the page", "kept": "Overlays read as on top"},
}

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('DEPTH-1', 'light'), ('DEPTH-2', 'soft'), ('DEPTH-4', 'decor')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False

for _sid, _skey in [('DEPTH-1', 'press')]:  # the usual value of the others is not named by the fact: only possible
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
