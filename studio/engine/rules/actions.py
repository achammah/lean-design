"""Questions and calculations for the subject "Action model and affordances" (contract: studio/DECIDE.md).
Helpers come from colour.py. Code measures; the decision model gives every verdict."""
from collections import Counter

from .colour import (Q, add_text, ACTIONS, BUTTONS, CHECKS, INPUTS, area, children_of, contrast_of, entry, fact, hsl, is_colour, lim, measured,
                     not_still, num, of, q, rgb, texts)

TARGETS = BUTTONS + CHECKS + ("tab", "segment")   # a glyph such as more or close is drawn smaller than the control that holds it
ITEM_KINDS = ("list-item", "card", "post", "event", "review", "message", "user")


def leaves(s, *kinds):
    """Elements of these kinds that hold no other element of these kinds: a row of buttons is tagged as a button too, and is no control itself."""
    pool = [e for e in s.elements if e.kind in kinds]
    return [e for e in pool if not any(o is not e and o.id.startswith(e.id + ".") for o in pool)]


def touch(s):
    return s.device in ("phone", "tablet")


def small_side(e):
    return e.side


def gap_between(a, b):
    """Empty space between two boxes that stand side by side or one over the other; None when they are not neighbours."""
    dx = max(b.box[0] - a.box[2], a.box[0] - b.box[2])
    dy = max(b.box[1] - a.box[3], a.box[1] - b.box[3])
    if dx >= 0 and dy >= 0:
        return None
    if dx >= 0 and dy < 0:
        return dx
    if dy >= 0 and dx < 0:
        return dy
    return 0.0


def words(t):
    return len(t.split())


def has_look(e):
    return bool(e.fill or e.border)


def is_solid(e):
    """A filled button: its own fill is a colour or dark, and it differs from the ground under the box. Coloured text is no fill."""
    x = hsl(e.fill) if e.fill and rgb(e.fill) else None
    if not x or x[2] >= 0.75 or not (is_colour(e.fill) or x[2] < 0.35):  # a pale tint (lightness 0.75 or more) is a ground tint, not a filled button
        return False
    ground = e.ink.ground if e.ink and e.ink.ground else ""
    if ground and rgb(ground) and rgb(ground) == rgb(e.fill):
        return False
    return not (e.ink and e.ink.colour and rgb(e.ink.colour) == rgb(e.fill))  # text in its own colour on that colour is no fill


# ---------- AFFORD-2 -----------------------------------------------------------------------------------------

def signs_of(e, ordinary):
    """How many of the signs fill, border and own colour a pressable element carries at rest."""
    n = 1 if e.fill else 0
    n += 1 if e.border else 0
    n += 1 if (e.ink and e.ink.colour and ordinary and e.ink.colour != ordinary) else 0
    return n


def facts_afford_2(s):
    rid = "AFFORD-2"
    out = []
    body = Counter(e.ink.colour for e in texts(s) if e.kind in ("body", "label", "caption") and e.ink.colour)
    ordinary = body.most_common(1)[0][0] if body else ""
    pool = leaves(s, "button", "button-primary", "link", "tab")
    if pool:
        signs = sorted((signs_of(e, ordinary), e.id) for e in pool)
        bare = [i for n, i in signs if n == 0]
        f = measured("Fewest signs of being pressable on one action", signs[0][0], ">=", lim(rid, "affordNonHoverDifferentiators"), "", bare, "fill", tol=0)
        f.says = "Fewest signs of being pressable on one action: %d (%d of %d have none)" % (signs[0][0], len(bare), len(pool))
        out.append(f)
    pills = [e for e in of(s, "badge", "tag") if e.fill and e.border]
    if pills:
        out.append(fact("Status marks drawn like buttons, with fill and border: %d" % len(pills), at=[e.id for e in pills], prop="border", now=len(pills)))
    return out


# ---------- AFFORD-3 -----------------------------------------------------------------------------------------

def look_of(e):
    return (e.fill, e.border, e.ink.weight if e.ink else 0, e.ink.colour if e.ink else "", e.ink.size if e.ink else 0, e.radius)


def facts_afford_3(s):
    rid = "AFFORD-3"
    classes = {
        "button": [e for e in leaves(s, "button", "button-primary") if e.state != "disabled"],
        "link": of(s, "link"),
        "heading": of(s, "title"),
        "input": [e for e in of(s, *INPUTS) if e.state != "disabled"],
        "plain text": of(s, "body"),
        "disabled": [e for e in s.elements if e.state == "disabled"],
    }
    classes = {k: v for k, v in classes.items() if v}
    if len(classes) < 2:
        return []
    names = list(classes)
    pairs = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = classes[names[i]][0], classes[names[j]][0]
            pairs.append((sum(1 for x, y in zip(look_of(a), look_of(b)) if x != y), names[i], names[j], a.id, b.id))
    pairs.sort()
    n, ca, cb, ia, ib = pairs[0]
    f = measured("Fewest differences between two classes", n, ">=", lim(rid, "affordStyleDimensionsDiffer"), "", [x for p in pairs if p[0] == n and n < (lim(rid, "affordStyleDimensionsDiffer") or 0) for x in p[3:]], "fill", tol=0)
    f.says = ("Fewest differences between two classes: %d (%s and %s)" % (n, ca, cb))[:90]
    out = [f]
    dis = [e for e in classes.get("disabled", []) if e.ink]
    live = [e for e in classes.get("button", []) + classes.get("link", []) if e.ink and contrast_of(e)]
    if dis and live and contrast_of(dis[0]):
        share = round(100 * (contrast_of(dis[0]) - 1) / max(contrast_of(live[0]) - 1, 0.01))
        g = fact("Disabled text strength against live text: %d%%" % share, at=[dis[0].id], prop="contrast", now=share, unit="%")
        target = lim(rid, "affordDisabledOpacity")
        if target is not None:
            g.limit, g.want = "about %s %%" % num(target), (target, target)
        out.append(g)
    return out


# ---------- AFFORD-4 -----------------------------------------------------------------------------------------

ON = ("active", "on", "checked", "selected")


def facts_afford_4(s):
    rid = "AFFORD-4"
    out = []
    groups = {}
    for e in of(s, "tab", "segment", "radio"):
        groups.setdefault((e.parent, e.kind), []).append(e)
    groups = {k: v for k, v in groups.items() if len(v) > 1}
    blind = [v for v in groups.values() if not any(m.state in ON for m in v)]
    if groups:
        out.append(fact("Sets of tabs, segments or radios with no chosen one marked: %d of %d" % (len(blind), len(groups)),
                        at=[m.id for v in blind for m in v], prop="state", now=len(blind)))
    chans = []
    for v in groups.values():
        on = [m for m in v if m.state in ON]
        off = [m for m in v if m.state not in ON]
        if on and off:
            chans.append((sum(1 for x, y in zip(look_of(on[0]), look_of(off[0])) if x != y), on[0].id))
    if chans:
        chans.sort()
        out.append(measured("Signs that tell the chosen one from the others", chans[0][0], ">=", lim(rid, "affordStateChannelsTarget"), "", [i for n, i in chans if n < (lim(rid, "affordStateChannelsTarget") or 0)], "state", tol=0))
    sw = of(s, "switch", "checkbox")
    if len(sw) > 1:
        looks = {(e.fill, e.border, e.state in ON) for e in sw}
        out.append(fact("Switches and checkboxes: %d, drawn in %d looks" % (len(sw), len(looks)), at=[e.id for e in sw], prop="state", now=len(looks)))
    return out


# ---------- AFFORD-5 -----------------------------------------------------------------------------------------

def facts_afford_5(s):
    flips = of(s, "play")
    if not flips:
        return []
    alone = []
    for e in flips:
        near = [c for c in s.elements if c is not e and c.parent == e.parent and (c.text or c.kind in ("progress-bar", "time-scrubber"))]
        if not near:
            alone.append(e.id)
    return [fact("Flip buttons with no word or progress beside them: %d of %d" % (len(alone), len(flips)), at=alone, prop="add", now=len(alone))]


# ---------- AFFORD-6 -----------------------------------------------------------------------------------------

def facts_afford_6(s):
    rid = "AFFORD-6"
    pool = [e for e in leaves(s, *TARGETS) if e.w > 0]
    if not pool:
        return []
    out = []
    bound = lim(rid, "affordHitAreaTouch") if touch(s) else lim(rid, "affordHitAreaPointer")
    pool.sort(key=small_side)
    f = measured("Smallest control, shorter side", round(small_side(pool[0])), ">=", bound, "px",
                 [e.id for e in pool if bound is not None and small_side(e) < bound - 1], "size")
    f.now = round(small_side(pool[0]))
    out.append(f)
    gaps = []
    for i, a in enumerate(pool):
        for b in pool[i + 1:]:
            g = gap_between(a, b)
            if g is not None and g < 40 and not a.id.startswith(b.id + ".") and not b.id.startswith(a.id + "."):
                gaps.append((g, a, b))
    if gaps:
        gaps.sort(key=lambda x: x[0])
        g, a, b = gaps[0]
        need = lim(rid, "affordTargetGap")
        out.append(measured("Tightest gap between neighbouring controls", round(g), ">=", need, "px", [a.id, b.id] if need is not None and g < need - 1 else [], "gap"))
        mixed = [(g, a, b) for g, a, b in gaps if is_solid(a) != is_solid(b)]
        if mixed:
            g, a, b = mixed[0]
            need = lim(rid, "affordOppositeGap")
            # only opposite acts (delete beside keep) need the wide gap, and code cannot tell them: the figure goes to the model, with no verdict
            f = measured("Gap between a solid and a plain control", round(g), ">=", None, "px", [a.id, b.id] if need is not None and g < need - 1 else [], "gap")
            if need is not None:
                f.says = ("Gap between a solid and a plain control: %d px (%s px if the acts are opposite)" % (round(g), num(need)))[:90]
            out.append(f)
    return out


# ---------- AFFORD-8 -----------------------------------------------------------------------------------------

def facts_afford_8(s):
    out = []
    pairs = []
    for e in leaves(s, "button", "button-primary"):
        for l in of(s, "link"):
            if e.parent == l.parent and e.parent and has_look(e) and not has_look(l):
                pairs.append((e, l))
    if not pairs:
        return out
    e, l = pairs[0]
    out.append(fact("Choices of a filled button beside a plain link: %d" % len(pairs), at=[p[1].id for p in pairs], prop="fill", now=len(pairs)))
    out.append(fact("Link is %d%% of the size of its button, contrast %s:1" % (round(100 * area(l.box) / max(area(e.box), 1)), round(contrast_of(l) or 0, 1)),
                    at=[l.id], prop="size", now=round(100 * area(l.box) / max(area(e.box), 1)), unit="%"))
    return out


# ---------- AFFORD-9 -----------------------------------------------------------------------------------------

def facts_afford_9(s):
    rid = "AFFORD-9"
    icons = of(s, "icon-button")
    out = []
    bare = [e for e in icons if not e.text and not [c for c in children_of(s, e) if c.text]]
    if icons:
        out.append(fact("Icon-only controls: %d of %d" % (len(bare), len(icons)), at=[e.id for e in bare], prop="words", now=len(bare)))
    labelled = [e for e in of(s, "button", "button-primary") if e.text]
    if labelled:
        longest = max(labelled, key=lambda e: words(e.text))
        out.append(measured("Longest button label, words", words(longest.text), "<=", lim(rid, "affordButtonLabelWords", "hi"), "",
                            [longest.id] if (lim(rid, "affordButtonLabelWords", "hi") or 99) < words(longest.text) else [], "words", tol=0))
        one = [e for e in labelled if words(e.text) == 1]
        out.append(fact("Buttons with a one word label: %d of %d" % (len(one), len(labelled)), at=[e.id for e in one], prop="words", now=len(one)))
    return out


# ---------- AFFORD-10 ----------------------------------------------------------------------------------------

def main_button(s, solid):
    """The one filled button that stays: a primary button inside a row of actions, else the strongest fill, ties to the lowest then the rightmost."""
    if not solid:
        return None
    rows = [e for e in solid if e.kind == "button-primary" and (s.get(e.parent) is not None and s.get(e.parent).kind == "button-row")]
    words = Counter((e.text or "").strip().lower() for e in solid)
    single = [e for e in solid if words[(e.text or "").strip().lower()] < 3]  # a set of identical row buttons is never the main one
    free = [e for e in single if not any(w in e.id for w in ("pagination", "list-item", "table-", "tabs", "menu"))]  # not inside a row, a pager or a menu
    pool = rows or free or single or solid

    def strength(e):
        c = (e.fill or "").lstrip("#")
        return -(sum(int(c[i:i + 2], 16) for i in (0, 2, 4)) / 3) if len(c) == 6 else 0  # darker fill is stronger
    return max(pool, key=lambda e: (strength(e), e.box[3], e.box[2]))


def facts_afford_10(s):
    rid = "AFFORD-10"
    btn = [e for e in of(s, *BUTTONS) if e.state != "disabled" and e.text]
    if not btn:
        return []
    solid = [e for e in btn if is_solid(e)]
    out = []
    if len(btn) > 1 and solid:     # a lone button needs no main one; a screen with no filled button has too few, not too many
        main = main_button(s, solid)
        f = measured("Solid buttons on the screen", len(solid), "==", lim(rid, "affordPrimaryFills"), "",
                     [e.id for e in solid if e is not main] if len(solid) != (lim(rid, "affordPrimaryFills") or 1) else [], "fill", tol=0)
        f.main = [main.id] if main is not None else []  # the one that stays filled
        f.ask = "one"
        out.append(f)
    looks = {(e.fill, e.border, e.radius) for e in btn}
    common = Counter((e.fill, e.border, e.radius) for e in btn).most_common(1)[0][0]
    own = measured("Button looks in use", len(looks), "<=", None, "", [e.id for e in btn if (e.fill, e.border, e.radius) != common], "fill", tol=0)
    own.ask = "looks"                       # a fact belongs to the question that it measures (decide.facts_by_question)
    out.append(own)
    heights = sorted({round(e.h) for e in btn})
    scale = lim(rid, "affordButtonHeights")
    off = [e for e in btn if scale and all(abs(e.h - h) > 1 for h in scale)]
    f = fact("Button heights: %s px" % ", ".join(str(h) for h in heights), "", None, [e.id for e in off], "height", len(heights))
    if scale:
        f.limit, f.holds = "one of %s px" % ", ".join(str(h) for h in scale), not off
    f.ask = "looks"
    out.append(f)
    quiet = [e for e in btn if not is_solid(e)]
    more = measured("Quieter buttons beside the main one", len(quiet), "<=", lim(rid, "affordSecondaryActions"), "",
                    [e.id for e in quiet] if len(quiet) > (lim(rid, "affordSecondaryActions") or 99) else [], "count", tol=0)
    more.ask = "quiet"                      # too many quiet buttons is no proof that a button is filled: it is evidence for no question of the rule
    out.append(more)
    return out


# ---------- AFFORD-11 ----------------------------------------------------------------------------------------

def facts_afford_11(s):
    out = []
    pops = of(s, "popover", "tooltip")
    own = []
    for p in pops:
        if [c for c in children_of(s, p) if c.kind in BUTTONS]:
            own.append(p.id)
    if pops:
        out.append(fact("Popovers and tooltips that carry a button: %d of %d" % (len(own), len(pops)), at=own, prop="remove", now=len(own)))
    return out


# ---------- AFFORD-12 and 13 ---------------------------------------------------------------------------------

def _item_sets(s):
    return [m for m in s.sets().values() if m[0].kind in ITEM_KINDS]


def facts_afford_12(s):
    out = []
    for members in _item_sets(s):
        with_ctl = [m for m in members if [c for c in children_of(s, m) if c.kind in BUTTONS]]
        per = max(len([c for c in children_of(s, m) if c.kind in BUTTONS]) for m in members)
        out.append(fact("Items with their own buttons at rest: %d of %d, up to %d each" % (len(with_ctl), len(members), per),
                        at=[m.id for m in with_ctl], prop="remove", now=len(with_ctl)))
        break
    return out


def facts_afford_13(s):
    out = facts_afford_12(s)
    menus = of(s, "menu")
    if menus:
        lone = [m.id for m in menus if not [c for c in children_of(s, m) if c.kind == "divider"]]
        out.append(fact("Menus with no divider between groups: %d of %d" % (len(lone), len(menus)), at=lone, prop="add", now=len(lone)))
    return out


# ---------- AFFORD-14 and 15 ---------------------------------------------------------------------------------

def facts_afford_14(s):
    free = of(s, "input", "textarea")
    pick = of(s, "select")
    if not free and not pick:
        return []
    return [fact("Free text fields: %d; lists or pickers: %d" % (len(free), len(pick)), at=[e.id for e in free], prop="kind", now=len(free))]


def facts_afford_15(s):
    if not s.elements:
        return []
    marks = of(s, "close")
    crumbs = of(s, "breadcrumb")
    out = [fact("Close marks: %d; breadcrumb trails: %d" % (len(marks), len(crumbs)), at=[], prop="add", now=len(marks) + len(crumbs))]
    low = [e for e in of(s, *BUTTONS, "close") if e.box[1] >= s.height]
    if low:
        out.append(fact("Buttons that start below the fold: %d" % len(low), at=[e.id for e in low], prop="place", now=len(low)))
    return out


# ---------- the rules ----------------------------------------------------------------------------------------

RULES = {
    "AFFORD-1": not_still("needs competitors and the release history", "Keep a known pattern or give the reason for a new one", "Familiar patterns, changes staged"),
    "AFFORD-2": entry("still", (), [
        q("sign", "Does every action carry a visible sign at rest that it can be pressed: fill, border, own colour or underline?",
          "Each button, link and tab shows a fill, a border or its own colour before any hover.",
          "Some actions look like plain text, so nothing says they can be pressed."),
        q("honest", "Are status marks drawn flat, without the border and fill of a button?",
          "Only actions wear a button look; status is flat text or a small label.",
          "Status marks wear borders and fills that invite a press but would do nothing.")],
        facts_afford_2, "Give {at} a fill, border or own colour that says it can be pressed", "Pressable things look pressable"),
    "AFFORD-3": entry("still", (), [
        q("distinct", "Do buttons, headings, links, inputs, disabled items and plain text each look different from each other?",
          "Each class differs from the others in fill, border, weight, colour or underline.",
          "Two classes, such as buttons and headings or disabled items, look the same at rest.")],
        facts_afford_3, "Give the classes of {at} one visible difference each", "Each kind of element looks its own"),
    "AFFORD-4": entry("still", (), [
        q("state", "Can you read the current setting of each toggle, switch, tab and segmented control from this picture alone?",
          "The chosen tab, the on or off switch and the checked box are plain to see.",
          "A control's current setting only shows by pressing it.")],
        facts_afford_4, "Show the current setting of {at} in its own drawing", "A control shows its current setting"),
    "AFFORD-5": entry("still", ("play",), [
        q("confirm", "Where one button flips between two opposite acts, does a word or a progress bar beside it say the current state?",
          "A label or progress bar tells whether it is playing or paused, apart from the icon.",
          "The icon is the only sign, so it reads as either the state or the act to come.")],
        facts_afford_5, "Add a state label beside the flip button {at}", "Flip buttons say their current state"),
    "AFFORD-6": entry("still", (), [
        q("size", "Is every pressable control large enough for the way it is used on this screen, finger or pointer?",
          "Every control is comfortable to hit, with padding where the glyph is small.",
          "Some controls, such as small icons, are too small to hit with confidence."),
        q("apart", "Is there a clear gap between neighbouring controls?",
          "Neighbours have a clear gap, wider where the acts are opposite.",
          "Neighbouring controls almost touch, or opposite acts sit close together."),
        q("place", "Does the action that ends the task sit near the last input, in easy reach?",
          "The sending action stands right below or beside the last field.",
          "The sending action is far from the last field, for example in the top bar.")],
        facts_afford_6, "Enlarge the controls of {at} to {want}", "Controls are easy to hit and apart"),
    "AFFORD-7": entry("still", (), [
        q("map", "Does the position or direction of each control show what it acts on, without a label?",
          "Controls stand in the same layout as the things they drive.",
          "Controls are laid out in an order that does not match their targets, so you must try them.")],
        None, "Lay out the controls in the order of the things they act on", "Controls mirror what they drive"),
    "AFFORD-8": entry("still", (), [
        q("equal", "Are rival choices given equal weight, with plain links used only for going somewhere?",
          "Both choices are buttons of the same weight; only real navigation is a link.",
          "One choice is a large filled button and the rival is a faint link, steering the person away from their choice.")],
        facts_afford_8, "Give the rival choices of {at} the same weight", "Rival choices have equal weight"),
    "AFFORD-9": entry("still", (), [
        q("icons", "Outside the few well known glyphs, does each icon control have a visible word or label?",
          "Icon controls are labelled, or are home, search, back, close or menu.",
          "Several icon controls have no word, so you must guess what they do."),
        q("verbs", "Does each action button say what it will do, with a verb and its object, in few words?",
          "Buttons say what happens: a verb and the thing it acts on.",
          "Buttons say only OK, Yes, Submit or More, or run to a long clause.")],
        facts_afford_9, "Label the icon controls {at} and name the act on each button", "Actions are named by what they do"),
    "AFFORD-10": entry("still", (), [
        q("one", "Is there exactly one dominant primary action on this screen or surface, and the rest quieter?",
          "One solid high contrast button; secondary acts are outlined and the rest are links.",
          "No clear main action, or two or more solid buttons of equal weight compete."),
        q("danger", "Is a destructive act kept quiet unless it is the confirmation of this surface?",
          "A destructive act is plain or outlined; solid red stands only on its confirm step.",
          "A solid red delete button competes with the main action."),
        q("looks", "Do the buttons share one look, with at most a solid and an outlined style plus links?",
          "Buttons come in two styles and one set of heights.",
          "Many button styles or heights appear on one screen.")],
        facts_afford_10, "Keep one solid button; make {at} quieter", "One main action, the rest quieter"),
    "AFFORD-11": entry("still", ("popover", "tooltip"), [
        q("dup", "Does each light-dismiss popover hold only its real action, with no Close button that a click outside already does?",
          "The popover holds only its real action.",
          "The popover carries a Close or Apply button that click-out, Esc or instant apply already covers.")],
        facts_afford_11, "Remove the extra button from {at}", "No duplicate of an easy dismissal"),
    "AFFORD-12": entry("still", ("list-item", "card", "post", "event", "review", "message", "user"), [
        q("clean", "Does each item in a reading view show a clean composed view, with no remove, edit or move buttons at rest?",
          "Items show their content; editing starts by an explicit gesture.",
          "Every item permanently wears edit, remove or move buttons.")],
        facts_afford_12, "Hide the edit buttons of {at} until the person asks", "Reading views carry no edit chrome"),
    "AFFORD-13": entry("still", (), [
        q("menu", "Are the actions on an object offered in its own menu, not repeated on every row?",
          "A kebab or context menu holds the object actions, anchored to the object.",
          "The same action buttons sit on every row at rest."),
        q("apart", "In an open menu, are the related actions grouped and the destructive one set apart?",
          "Edit and move come first; the destructive act stands apart behind a divider.",
          "The menu is one unordered list ending in Delete right beside Rename.")],
        facts_afford_13, "Move the row actions of {at} into one object menu", "Object actions live in a menu"),
    "AFFORD-14": entry("still", ("input", "textarea", "select"), [
        q("pick", "Where the valid answers are a known set, such as people, countries or statuses, is the field a list or type-ahead rather than free text?",
          "Known sets are picked from a visible or searchable list.",
          "A free text box asks the person to remember and retype an exact value.")],
        facts_afford_14, "Turn the free text field {at} into a searchable list", "Choose from a list, never recall"),
    "AFFORD-15": entry("still", (), [
        q("exit", "Is there a clearly labelled way out of this step, such as cancel, back or home, above the fold?",
          "A visible exit stands above the fold on every step.",
          "The only way out is to finish the flow or use the browser."),
        q("trail", "On a page deep in the product, does a trail of links name each level above it?",
          "A breadcrumb shows each parent as a link.",
          "A deep page shows only its own title, with no way up.")],
        facts_afford_15, "Add a visible exit and a trail of links to {at}", "A visible way out on every step"),
    "AFFORD-16": not_still("needs a drag in motion", "Make a dragged element follow the pointer one to one", "Drags follow the finger"),
    "AFFORD-17": not_still("needs key presses in the fields", "Silence shortcuts while a person types", "Shortcuts stay out of the way"),
}


TEXT = {
    "AFFORD-2": {"say": "Everything that can be pressed looks pressable; what does nothing looks flat.", "qs": {
        "sign": Q("Make the actions look pressable", "These actions have no fill, border or colour of their own: {at}.", "Some actions look like plain text.",
                  "Give {at} a fill, a border or a link colour that differs from body text.",
                  "Every action shows it can be pressed", "People skip actions they cannot see.", "Fewest signs"),
        "honest": Q("Flatten the marks that do nothing", "These status marks look like buttons: {at}.", "Status marks wear borders and fills like buttons.",
                    "Remove the border and fill from {at}. Show the status as plain text.",
                    "Only buttons look like buttons", "People press what looks like a button and nothing happens.", "Status marks")}},
    "AFFORD-3": {"say": "Buttons, headings, links and inputs each look different from the others.", "qs": {
        "distinct": Q("Make each kind of element differ", "Two kinds of element look almost identical: {at}.", "Buttons, headings or disabled items look alike.",
                      "Change the fill, border or weight of one of {at}. The two must differ at a glance.",
                      "Every kind of element looks its own", "When a button looks like a heading, people cannot tell what to press.", "Fewest differences")}},
    "AFFORD-4": {"say": "A control shows its current setting without being pressed.", "qs": {
        "state": Q("Show the chosen setting", "These tabs or segments show no chosen one: {at}.", "The current setting of some controls is not visible.",
                   "Mark the chosen one in {at} with a fill, a bold label or an underline.",
                   "The chosen setting is visible", "People must press a control just to learn what it is set to.", "Sets of tabs")}},
    "AFFORD-5": {"say": "A button that flips between two meanings has a label for the current state.", "qs": {
        "confirm": Q("Label the flip button", "These flip buttons have no word or progress bar beside them: {at}.", "The icon alone shows the state, and can be read two ways.",
                     "Add a word such as Paused or Playing beside {at}.",
                     "A label states the current state", "A lone play icon can mean it is playing, or that pressing it plays.", "Flip buttons")}},
    "AFFORD-6": {"say": "Controls are big and spaced apart; the finishing action sits by the last field.", "qs": {
        "size": Q("Enlarge the small controls", "These controls are smaller than {want} pixels, the smallest {now}: {at}.", "Some controls are too small to hit with confidence.",
                  "Make {at} at least {want} pixels high and wide. Add padding if the icon is small.",
                  "Every control at least {want} pixels", "Small targets are missed, and people tap the wrong one.", "Smallest control"),
        "apart": Q("Space the controls apart", "Controls {at} are only {now} pixels apart, and {want} is needed.", "Neighbouring controls almost touch.",
                   "Move {at} apart until the gap is at least {want} pixels.",
                   "Gaps of {want} pixels or more", "Close controls cause mis-taps, worst on buttons that do opposite things.", "Tightest gap"),
        "place": Q("Put the action next to the last field", "The action that finishes the task is far from the last field.", "The action that finishes the task is far from the last field.",
                   "Move the finishing button directly below the last field.",
                   "The button sits right under the last field", "People look for the button where their eyes ended, and miss it elsewhere.")}},
    "AFFORD-7": {"say": "Controls are laid out like the things they drive.", "qs": {
        "map": Q("Match the controls to their targets", "Controls are laid out in a different order than the things they drive.", "Controls are laid out in a different order than the things they drive.",
                 "Reorder the controls to follow the layout of what they drive.",
                 "Each control sits like its target", "People must try every control to find which one does what.")}},
    "AFFORD-8": {"say": "Rival choices have the same weight; a link only goes somewhere.", "qs": {
        "equal": Q("Give both choices the same weight", "A faint link {at} sits next to a large filled button.", "One choice is a big button and the rival a faint link.",
                   "Draw {at} as a button of the same size and weight as the other choice.",
                   "Both choices look equally important", "A faint choice steers people away from what they really meant to do.", "Choices of a filled")}},
    "AFFORD-9": {"say": "Icon buttons carry a word, except the few every person knows.", "qs": {
        "icons": Q("Add words to icon buttons", "These icon buttons have no word: {at}.", "Several icon buttons have no word.",
                   "Write the action as a short word beside each of {at}.",
                   "Every icon button has a word", "People guess what an icon does and sometimes press the wrong one.", "Icon-only"),
        "verbs": Q("Name what each button does", "These buttons have a one-word label: {at}.", "Buttons say only OK, Yes, Submit or More.",
                   "Rename {at} with a verb and its object, such as Delete file.",
                   "Each button names its act", "A bare OK makes people reread the question to learn what happens.", "Buttons with a one word")}},
    "AFFORD-10": {"say": "A screen has one filled button; the other buttons are outlines or links.", "qs": {
        "one": Q("Keep one filled button", "{n} buttons are filled: {at}.", "No button stands out as the main one.",
                 "Keep {main} filled. Draw {at} as outlines.",
                 "Only {main} is filled", "With several filled buttons, nobody knows which one to press first.", "Solid buttons"),
        "danger": Q("Calm the delete button", "A solid red delete button competes with the main action.", "A solid red delete button competes with the main action.",
                    "Draw the delete button as an outline or a link. Fill it only on its confirm step.",
                    "Delete is plain until confirmed", "A bold red button invites a press of the one act that cannot be undone."),
        "looks": Q("Use two button styles", "Buttons come in {now} different looks: {at}.", "Buttons come in many styles and heights.",
                   "Restyle {at} as a filled button, an outline or a link, with one set of heights.",
                   "At most two button styles", "Many button styles make people wonder if the buttons do different things.", "Button looks")}},
    "AFFORD-11": {"say": "A pop-up holds only its real action; clicking away already closes it.", "qs": {
        "dup": Q("Remove the extra Close button", "These pop-ups carry their own button: {at}.", "A pop-up carries a Close or Apply button that clicking away already does.",
                 "Remove the button from {at}. Keep only the real action.",
                 "The pop-up holds only its real action", "A second way to do the same thing adds clutter and doubt.", "Pop-ups and tooltips")}},
    "AFFORD-12": {"say": "A reading page shows clean content; editing starts only when asked.", "qs": {
        "clean": Q("Hide the edit buttons at rest", "These items show their own edit buttons all the time: {at}.", "Every item shows edit, remove or move buttons at rest.",
                   "Show the buttons of {at} only on selection. Or move them into an Edit menu.",
                   "Items show content, not buttons", "Rows of buttons turn a page for reading into a form.", "Items with their own")}},
    "AFFORD-13": {"say": "The actions of one item sit in a menu on that item.", "qs": {
        "menu": Q("Move row actions into a menu", "These rows repeat the same action buttons: {at}.", "The same action buttons repeat on every row.",
                  "Replace the buttons of {at} with one menu button that opens the actions.",
                  "One menu button for each row", "Repeated buttons crowd the list and hide the content.", "Items with their own"),
        "apart": Q("Set Delete apart in the menu", "These menus have no line between groups: {at}.", "Delete sits right beside Rename in one unordered list.",
                   "Put the safe actions first. Add a line above Delete, and place it last in {at}.",
                   "Delete set apart below a line", "A Delete right beside Rename is pressed by mistake.", "Menus with no divider")}},
    "AFFORD-14": {"say": "People pick a value from a list when the valid values are known.", "qs": {
        "pick": Q("Turn the text box into a list", "A text box asks people to type a value they could pick.", "A box asks people to type something they could pick.",
                  "Replace {at} with a list or a search box that suggests the valid values.",
                  "Known values are picked, not typed", "Typos fail without warning when people must remember the exact value.", ""),}},
    "AFFORD-15": {"say": "Every step has a visible way out above the fold.", "qs": {
        "exit": Q("Add a visible way out", "No close mark or breadcrumb is visible on this step.", "No Cancel, Back or close mark is visible on this step.",
                  "Add a Cancel or Back button at the top or bottom of the step, in view.",
                  "A Cancel or Back is visible", "People who feel trapped abandon the whole flow.", "Close marks"),
        "trail": Q("Add a path back up", "A deep page shows only its own title, with no way up.", "A deep page shows only its own title, with no way up.",
                   "Add a trail of links at the top, such as Home, Settings, Email.",
                   "A trail of links shows each level", "People deep in a product cannot tell where they are or how to go up.")}},
}
add_text(RULES, TEXT)

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'AFFORD-1': 'Things stand where people expect them, and a big change comes as an option first.',
    'AFFORD-16': 'A dragged item follows the finger exactly and settles by how fast it was released.',
    'AFFORD-17': 'A one-key shortcut does nothing while a person types, and each shortcut shows beside its command.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('AFFORD-6', 'place'), ('AFFORD-7', 'map'), ('AFFORD-10', 'danger'), ('AFFORD-15', 'exit'), ('AFFORD-15', 'trail')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
