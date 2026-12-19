"""The tagged screen: every element with one name of its own, its box and what was measured on it.

The shape is fixed: other modules read it. The engine fills it from a picture, `tune/` fills it from a page's own code.
Everything is in CSS px. `unit` says how many picture px one CSS px is."""
from dataclasses import asdict, dataclass, field


@dataclass
class Ink:
    """How a text or an icon is drawn."""
    size: float = 0.0              # text: font size in px; icon: its longer side
    weight: int = 400              # 400, 500, 600, 700: the nearest one
    colour: str = ""               # "#1a1a1a"
    ground: str = ""               # the colour behind it
    contrast: float = 0.0          # WCAG ratio
    lines: int = 1
    leading: float = 0.0           # px from one line to the next, 0 for one line
    align: str = ""                # left, right, centre, or "" when one line cannot tell


@dataclass
class Element:
    id: str                        # its own name, by atomic level: "table-1.line-3.value-2"
    kind: str                      # the component or atom of the atlas: "table", "list-item", "button", "value"
    name: str                      # the kind in words: "Table"
    level: str                     # organism, molecule or atom
    box: tuple                     # x0, y0, x1, y1
    parent: str = ""               # id of the element that holds it, "" for the screen
    p: float = 1.0                 # how sure the name is
    layout: str = ""               # the name of its layout: "Title, value and delta"
    like: str = ""                 # id of the set it repeats in, the same for each member: "stat-row-1.stat"
    text: str = ""                 # the words it shows, in reading order
    ink: Ink | None = None         # atoms with words or an icon
    fill: str = ""                 # its own ground, when it differs from what it stands on
    border: str = ""               # "#dddddd 1px", "" for none
    radius: float | None = None
    shadow: bool = False
    state: str = ""                # "active" for the chosen one of a set, "disabled"
    hit: tuple = ()                # the box that the control is pressed on (its holder's box when the atom is only its text), else ()
    tail: str = ""                 # the last line of a text of several lines (a paragraph that atomclean joined), else ""
    under: str = ""                # id of the text that this text lies on (two texts on one place): reported once, as an overlap, and read by no other rule

    @property
    def side(self):
        """The short side of the control on its own box: its holder's box when the atom stands for the text of a field, select or button."""
        b = self.hit or self.box
        return min(b[2] - b[0], b[3] - b[1])

    @property
    def w(self): return self.box[2] - self.box[0]

    @property
    def h(self): return self.box[3] - self.box[1]


@dataclass
class Screen:
    width: float
    height: float
    unit: float = 1.0
    device: str = "desktop"        # desktop, tablet, phone
    kind: str = ""                 # "Invoices list"
    frame: str = ""                # "Top bar"
    arrangement: str = ""          # "One column"
    elements: list = field(default_factory=list)
    wall: bool = False             # a wall of media (engine/wall.py): only the rules of the gallery and media layouts are asked

    def get(self, id_): return next((e for e in self.elements if e.id == id_), None)
    def of(self, *kinds): return [e for e in self.elements if e.kind in kinds]
    def at(self, level): return [e for e in self.elements if e.level == level]
    def inside(self, id_): return [e for e in self.elements if e.id.startswith(id_ + ".")]
    def children(self, id_=""): return [e for e in self.elements if e.parent == id_]
    def sets(self):
        out = {}
        for e in self.elements:
            if e.like: out.setdefault(e.like, []).append(e)
        return {k: v for k, v in out.items() if len(v) > 1}
    def texts(self): return [e for e in self.elements if e.level == "atom" and e.text and e.ink]
    def as_dict(self): return asdict(self)

    @staticmethod
    def from_dict(d):
        els = [Element(**{**e, "box": tuple(e["box"]), "ink": Ink(**e["ink"]) if e.get("ink") else None}) for e in d["elements"]]
        return Screen(**{**d, "elements": els})


@dataclass
class Fact:
    """One calculation for one rule. Code measures; it never gives the verdict."""
    says: str                      # "Smallest text: 11 px"  (a name and a figure, at most 90 characters)
    limit: str = ""                # "at least 12 px"        (from the rule's typed value)
    holds: bool | None = None      # does the figure meet the limit; None when there is no limit to meet
    at: list = field(default_factory=list)      # ids of the elements it was measured on, the worst first, at most 12
    prop: str = ""                 # what would change: size weight colour ground contrast leading measure align gap inset edge
                                   # width height order count words fill border radius shadow icon state place kind add remove
    now: float | str | None = None
    want: tuple | None = None      # (least, most): a number or None on each side; a tuple of one word for a choice
    unit: str = ""
