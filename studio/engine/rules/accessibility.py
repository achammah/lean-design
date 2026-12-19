"""Subject: accessibility and semantics (A11Y-1 to A11Y-8). Most of it lives in the code, the accessibility tree or the keyboard;
only the halves that a still picture shows are asked: a label that shows, the size order of the headings, a flag that carries more than colour."""
from .data_money import TOL, Q, bound, colour_only_fact, entry, fact, far, ids, lim, meets, size_of

CONTROLS = ("input", "textarea", "select")


def _label_of(s, c):
    owner = next((f for f in s.of("field") if c.id.startswith(f.id + ".")), None)
    scope = s.inside(owner.id) if owner is not None else [e for e in s.elements if e.parent == c.parent]
    return [e for e in scope if e.kind == "label" and e.text.strip()]


# ================================================================ A11Y-1
def facts_a11y_1(s):
    out = []
    icons = [e for e in s.of("icon-button") if not e.text.strip() and not any(k.text.strip() for k in s.inside(e.id))]
    allb = s.of("icon-button")
    if allb:
        out.append(fact("%d of %d icon-only controls show no label" % (len(icons), len(allb)), "a visible label or a name beside each", not icons, ids(icons), "add", len(icons), ("label",)))
    fields = [c for c in s.elements if c.kind in CONTROLS]
    bare = [c for c in fields if not _label_of(s, c)]
    if fields:
        out.append(fact("%d of %d fields have no label of their own" % (len(bare), len(fields)), "each field shows a label, not the placeholder alone", not bare, ids(bare), "add", len(bare), ("label",)))
    return out


# ================================================================ A11Y-3
def facts_a11y_3(s):
    heads = [e for e in s.of("title") if e.ink and e.text.strip()]
    if not heads:
        return []
    top = max(size_of(e) for e in heads)
    lead = [e for e in heads if size_of(e) >= top - TOL]
    sizes = sorted({round(size_of(e)) for e in heads}, reverse=True)
    first = min(heads, key=lambda e: e.box[1])
    one = lim("A11Y-3", "a11yTopHeadingsPerPage")
    stay = min(lead, key=lambda e: e.box[1])  # the first of the tied headings stays the top heading
    f0 = fact("%d headings at the top size (%s px)" % (len(lead), round(top)), bound(one, "top heading"), meets(len(lead), one), ids([e for e in lead if e is not stay]), "count", len(lead), one, "headings")
    f0.main = [stay.id]
    return [
        f0,
        fact("Heading sizes from large to small: %s px" % ", ".join(str(x) for x in sizes[:6]), "", None, ids(heads), "size", len(sizes)),
        fact("The first heading on the page is %s px" % round(size_of(first)), "the first heading is the largest", size_of(first) >= top - TOL, [first.id], "order", round(size_of(first)), (round(top), None), "px"),
    ]


# ================================================================ A11Y-7
def facts_a11y_7(s):
    return colour_only_fact(s, "A11Y-7")


RULES = {
    "A11Y-1": entry(("field", "input", "textarea", "select", "icon-button"), [
        Q("icon", "Does each control that is only an icon also show a visible label or name?",
          "Every icon button has its word beside it or under it.", "Some icon buttons carry no word at all.",
          name="Add a word to each icon button", now="Icon buttons with no word: {at}.", now0="Some icon buttons show no word.",
          do="On {at}: write the name under or beside each icon.", done="Each icon button has a visible name",
          why="Readers guess what an icon alone does."),
        Q("label", "Does each field show a label of its own, not the placeholder alone?",
          "Each field has its label above or beside it.", "A field is named by its placeholder only, which vanishes when typing.",
          name="Give each field its own label", now="Fields with no label of their own: {at}.", now0="Some fields are named by their placeholder only.",
          do="On {at}: add a label above each field. Keep the placeholder as an example.", done="Each field has its own label",
          why="A placeholder vanishes on typing, and the reader forgets the question.")], facts_a11y_1,
        "Add a visible label to {at}", "Controls and fields show their names",
        say="Every control and field shows a name that people can read.", tags={'icon-only': 'icon', 'no label of their own': 'label'}),
    "A11Y-2": far("alt text lives in the code", "Give each picture and chart a text alternative", "Pictures have text alternatives"),
    "A11Y-3": entry(("title",), [
        Q("one", "Is there one clear top heading, larger than all the other headings?",
          "One heading leads and the others are smaller.", "Several headings share the top size, or the first heading is not the largest.",
          name="Give the page one top heading", now="Headings that share the top size: {at}.", now0="Several headings share the top size.",
          do="Keep {main} as the one top heading. Set {at} one size step smaller.", done="Only {main} has the top size",
          why="Readers cannot find the main title of the page.")], facts_a11y_3,
        "Give the page one top heading", "The heading outline is clear",
        say="A page has one top heading, and the others step down in size."),
    "A11Y-4": far("needs the keyboard walk", "Reach every control by keyboard", "Every control is reached by keyboard"),
    "A11Y-5": far("needs a screen reader and a message", "Announce updates politely", "Updates are announced"),
    "A11Y-6": far("the viewport tag is in the code", "Allow zoom", "Zoom is never disabled"),
    "A11Y-7": entry((), [
        Q("flag", "Does each problem flag carry an icon or a word as well as its colour, so it survives forced colours?",
          "Each flag has a shape, an icon or a word besides its colour.", "A flag is told by colour alone.",
          name="Add an icon or word to each flag", now="Flags that show colour alone: {at}.", now0="A flag is told by colour alone.",
          do="On {at}: add a word or an icon to each flag.", done="Each flag has an icon or a word",
          why="High contrast modes remove colour, and the flag disappears.")], facts_a11y_7,
        "Add an icon or a word to {at}", "Flags survive display settings",
        say="A flag always carries an icon or a word as well as its colour."),
    "A11Y-8": far("landmarks live in the code", "Divide the page into landmark regions", "The page has landmark regions"),
}

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'A11Y-2': 'Every picture or chart that carries information has a text version; decoration has none.',
    'A11Y-4': 'Every control is reached by keyboard in reading order, and a focused field is never hidden.',
    'A11Y-5': 'A message that appears without focus, such as Saved, is read aloud politely.',
    'A11Y-6': 'People can always zoom the page, and everything stays usable when enlarged.',
    'A11Y-8': 'The page has regions: one main, a header, a menu and a footer, each named.',
}.items():
    RULES[_id]["say"] = _say
