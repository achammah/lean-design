"""A place that the decision model marked is kept only where the rule's own measure agrees with it.

The model says "these buttons are filled", "this bar has nothing pressable". Where the rule has a measure on the part, the part is read again
here: a button with an outline and no fill is not filled; a control with a border or a link colour is pressable; a main colour that the
screen carries through its own text and marks is the brand's colour, not an unchosen default. A question whose every marked part fails
this check is withdrawn: no change, no cost (the rule is `not_visible`, it says why). Thresholds are in docs/ENGINE.md ("Place checks")."""
import re

from .rules.actions import leaves, signs_of
from .rules.colour import BUTTONS, hsl, is_colour, texts

BRAND_HUE_BAND = 15          # degrees: a colour within this band of the main colour is the same hue
BRAND_CARRIERS = 3           # other parts that carry that hue (text, mark or fill) before it counts as the product's own colour
BRAND_KINDS = 2              # ... of at least this many kinds of part
ARROW_EM = 0.6              # an icon smaller than this share of the text beside it is a disclosure arrow, no icon of a family
PRESSABLE_KINDS = ("button", "button-primary", "link", "tab")


def ordinary_colour(screen):
    """The colour of ordinary text: the most common ink of body, label and caption."""
    from collections import Counter
    body = Counter(e.ink.colour for e in texts(screen) if e.kind in ("body", "label", "caption") and e.ink.colour)
    return body.most_common(1)[0][0] if body else ""


def inside(screen, e):
    return [o for o in screen.elements if o.id == e.id or o.id.startswith(e.id + ".")]


WHITE = 0.97                 # a fill this light is white: with an outline it is an outline button, not a filled one


def filled(screen, e):
    """The marked button is filled: it has a fill of its own (tagging keeps a fill only where it differs from the ground behind the box by 8 or more
    in some channel) and that fill is not white drawn with an outline. A pale tint (pink, blue) is a fill; a white or ground-coloured outline button is not."""
    from .rules.colour import hsl
    if not e.fill:
        return False
    light = (hsl(e.fill) or (0, 0, 0))[2]
    return not (light >= WHITE and e.border)


def unsigned(screen, e):
    """The marked control, or a control inside the marked holder, carries no fill, border or colour of its own."""
    own = ordinary_colour(screen)
    pool = [e] if e.kind in PRESSABLE_KINDS else [c for c in leaves(screen, *PRESSABLE_KINDS) if c in inside(screen, e)]
    return not pool or any(signs_of(c, own) == 0 for c in pool)


def hue_of(colour):
    x = hsl(colour) if colour else None
    return x[0] if x and is_colour(colour) else None


def not_carried(screen, e):
    """The main colour stands alone: fewer than BRAND_CARRIERS other parts, of BRAND_KINDS kinds, carry its hue in their text or fill."""
    hue = hue_of(e.fill) if e.fill else hue_of(e.ink.colour if e.ink else "")
    if hue is None:
        return True
    carriers = []
    for o in screen.elements:
        if o is e:
            continue
        for colour in ((o.ink.colour if o.ink else ""), o.fill):
            h = hue_of(colour)
            if h is not None and min(abs(h - hue), 360 - abs(h - hue)) <= BRAND_HUE_BAND:
                carriers.append(o)
                break
    return not (len(carriers) >= BRAND_CARRIERS and len({o.kind for o in carriers}) >= BRAND_KINDS)


def budget(screen, ids):
    """HIER-8: of the texts the model called bold or coloured, those that are (weight 600 or more, or a saturated colour that is no near-black ink);
    they are a fault only when they are more than the rule's own limit of strong colours (`strongColourMost`)."""
    from .rules.hierarchy import colour_has_a_job as job, emphasised, limit
    marked = [i for i in ids if screen.get(i) is not None and screen.get(i).ink and screen.get(i).ink.colour and emphasised(screen.get(i))
              and not job(screen, screen.get(i))]
    return marked if len(marked) > limit("HIER-8", "strongColourMost", 3, "hi") else []


def title_case(screen, e):
    """COPY-4.case: the marked text is in Title Case or capitals by the rule's own measure (one word, or an acronym, is neither)."""
    from .rules.copy_words import title_cased
    return bool(e.text) and title_cased(e)


def one_icon_family(screen, ids):
    """CRAFT-13.set: a disclosure arrow (a mark under ARROW_EM of the text beside it, or one inside a select) is no icon of the family; a family needs two icons."""
    marked = [screen.get(i) for i in ids if screen.get(i) is not None and screen.get(i).kind == "icon"]
    real = []
    for e in marked:
        holder = screen.get(e.parent) if e.parent else None
        near = [t for t in screen.elements if t.ink and t.text and t.parent == e.parent and t.ink.size > 0]
        side = max(e.w, e.h)
        if (holder is not None and holder.kind == "select") or (near and side < ARROW_EM * near[0].ink.size):
            continue
        real.append(e.id)
    return real if len(real) >= 2 else []


CORNER_W, CORNER_H = 0.25, 0.12      # the top-left corner of the screen, as shares of its width and height: where a product name or a logo stands
NEAR_MISS = (1.0, 8.0)                # css px: another part's left edge this far from a part's own is a near miss; closer is one edge (noise), farther is no line to share


def product_named(screen, ids):
    """NAV-1.site: 'no product name or logo': withdrawn when a text of 3 letters or more, or a logo, stands in the top-left corner (a name in the side menu counts)."""
    for e in screen.elements:
        corner = e.box[0] <= CORNER_W * screen.width and e.box[3] <= CORNER_H * screen.height
        if corner and (e.kind == "logo" or (e.ink and e.text and sum(c.isalpha() for c in e.text) >= 3)):
            return []
    return list(ids)


def person_mixed(screen, ids):
    """COPY-4.person: 'my and your are both used': a hint or a prompt example speaks in the person's voice on purpose, so it is left out; both words must remain."""
    import re
    marked = [screen.get(i) for i in ids if screen.get(i) is not None and screen.get(i).kind not in ("hint", "input", "textarea", "search-field")]
    my = [e for e in marked if re.search(r"\bmy\b", e.text or "", re.I)]
    your = [e for e in marked if re.search(r"\byour\b", e.text or "", re.I)]
    return [e.id for e in marked] if my and your else []


def near_miss_edge(screen, e):
    """GEST-4.line: 'the left edge misses the shared line by a few pixels': true only when another part's left edge lies within NEAR_MISS of this part's own."""
    others = [o for o in screen.elements if o is not e and not o.id.startswith(e.id + ".") and not e.id.startswith(o.id + ".") and o.level != "atom"]
    gaps = [abs(o.box[0] - e.box[0]) for o in others]
    return any(NEAR_MISS[0] < g <= NEAR_MISS[1] for g in gaps) and not any(g <= NEAR_MISS[0] and g > 0 for g in gaps)


def last_line_alone(screen, ids):
    """TYPE-3.ends: 'a heading or paragraph ends on a single word': kept only for marked parts that hold a text of several lines whose last line is one word."""
    lone = []
    for i in ids:
        e = screen.get(i)
        if e is None:
            continue
        for o in [e] + [x for x in screen.elements if x.id.startswith(e.id + ".")]:
            if o.ink and o.ink.lines >= 2 and len((o.tail or "").split()) == 1:
                lone.append(i)
                break
    return lone


def own_box_known(screen, e):
    """SPACE-6.size, AFFORD-6.size: a control atom is measured on its own box (`hit`); the box of its text is no size of the control."""
    return e.level != "atom" or e.kind not in ("select", "input", "tab", "button", "button-primary", "link") or bool(e.hit)


COMPARED = re.compile(r"%|\bprevious\b|\bprior\b|\bvs\.?\s|\bversus\b|\blast (?:week|month|year|period)\b|\btarget\b|\bcompared\b", re.I)


def lacks_comparison(screen, e):
    """DATA-3.compare: a figure that carries a percent, a previous value or a target in its own text has its comparison beside it."""
    return not COMPARED.search(e.text or "")


def has_peers(screen, e):
    """GEST-2.alike, XCON-1.alike: a kind with one member on the screen cannot look unlike the others of its kind (DEPTH-4 is left out: one button can look like another kind of control; tests/engine/test_clear_texts.py) (the kind of a part is the kind of its one control, when it has one)."""
    def kind_of(x):
        controls = [c for c in screen.elements if c.parent == x.id and c.level == "atom" and c.kind in ("button", "button-primary", "select", "input", "tab")]
        return controls[0].kind if len(controls) == 1 else x.kind
    mine = kind_of(e)
    return sum(1 for o in screen.elements if o is not e and kind_of(o) == mine and o.level == e.level) >= 1


CHECK_MEASURED = ("COPY-4.person", "SPACE-6.size", "AFFORD-6.size", "DATA-3.compare", "GEST-2.alike", "XCON-1.alike")       # questions whose parts are checked even when the rule's own fact named them (the fact lists hints, and text boxes of controls)
SINGLE = {"DATA-3.compare": lacks_comparison, "GEST-2.alike": has_peers, "XCON-1.alike": has_peers, "SPACE-6.size": own_box_known, "AFFORD-6.size": own_box_known, "GEST-4.line": near_miss_edge, "COPY-4.case": title_case, "AFFORD-10.one": filled, "AFFORD-2.sign": unsigned, "COLOR-11.brand": not_carried}
SETS = {"TYPE-3.ends": last_line_alone, "NAV-1.site": product_named, "COPY-4.person": person_mixed, "HIER-8.budget": budget, "CRAFT-13.set": one_icon_family}


def keep(rule_id, key, screen, ids):
    """The marked parts that the rule's measure confirms; all of them when the question has no check."""
    name = "%s.%s" % (rule_id, key)
    if name in SETS:
        return SETS[name](screen, ids)
    check = SINGLE.get(name)
    if check is None:
        return list(ids)
    return [i for i in ids if screen.get(i) is not None and check(screen, screen.get(i))]
