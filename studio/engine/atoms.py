"""The atoms of each frame: which piece is each word, each picture and each sign, and how the frame is built.

For every frame one call to Decision 2 on its cut-out asks, for each word inside it, what piece of the
interface the words are, for each picture what it shows, and for each facet of the component which
option fits. The facet answers name the layout of the frame."""
from concurrent.futures import ThreadPoolExecutor

from . import data
from .atlas import atomic as AT
from .atlas import facets as FACETS
from .boxes import area, inside, intersection, to_share

WORD = {
    "title": "the title of the whole block or page", "name": "the name of one thing or person",
    "subtitle": "a second line under a title or a name", "body": "running text, a sentence or more",
    "label": "a word that says what a value, a field or a menu line is",
    "value": "a number, an amount or a fact that answers", "caption": "a small side note",
    "time": "a date, a time or how long ago", "count": "how many things", "delta": "a change up or down",
    "tag": "a short word in a small coloured shape: a state or a kind", "button-primary": "the words of the main button",
    "button": "the words of another button", "link": "words to press that lead on",
    "tab": "one choice of a set of views", "select": "the chosen word of a list that opens",
    "hint": "grey words in an empty field", "crumb": "one step of a path", "column-head": "the head of a column",
    "key": "a key of the keyboard", "price": "a price", "unit": "a unit", "eyebrow": "a small line above a title",
    "axis-x": "a mark on the axis of a chart", "legend": "a name in the key of a chart",
}
PICTURE = {
    "avatar": "the face or the sign of a person", "logo": "the mark of a company or a product",
    "image": "a photo or a picture of a thing", "illustration": "a drawing", "icon": "a small sign",
    "map": "a map", "video": "a film", "plot-line": "a line chart", "plot-bars": "a bar chart", "plot-ring": "a ring chart",
}
BOXED_WORDS = ("tag", "button", "button-primary", "select", "hint", "tab", "key", "link")   # the box of the whole control
ORDINAL = ("first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth")
MAX_WORDS, MAX_PICTURES = 36, 8


def cutout(image, box, pad=0.02):
    width, height = image.size
    margin = pad * max(box[2] - box[0], box[3] - box[1]) + 4
    crop = image.crop([int(max(0, box[0] - margin)), int(max(0, box[1] - margin)),
                       int(min(width, box[2] + margin)), int(min(height, box[3] + margin))])
    zoom = min(1400 / max(crop.size), max(1, 420 / max(1, min(crop.size))))
    if abs(zoom - 1) > 0.02:
        crop = crop.resize((max(8, int(crop.size[0] * zoom)), max(8, int(crop.size[1] * zoom))))
    return crop


def facet_key(facet):
    return "f__" + AT.slug(facet).replace("-", "_")


class AtomReader:
    def __init__(self, decider, image, words, pieces, parts):
        self.decider, self.image, self.words, self.pieces, self.parts = decider, image, words, pieces, parts
        self._owner = {}

    def owner(self, box, share=0.8):
        """The smallest frame that holds the box: an atom belongs to exactly one frame."""
        key = (tuple(box), share)
        if key not in self._owner:
            holders = [q for q in self.parts if inside(box, q["b"], share)]
            self._owner[key] = min(holders, key=lambda q: area(q["b"]))["id"] if holders else None
        return self._owner[key]

    def box_of_control(self, word_box):
        """The drawn box that holds one line of words and is not much larger than it (a button, a tag)."""
        height, width = word_box[3] - word_box[1], word_box[2] - word_box[0]
        for box in sorted(self.pieces["boxes"], key=area):
            if inside(word_box, box, 0.85) and (box[3] - box[1]) < 3.2 * height and (box[2] - box[0]) < width + 9 * height:
                return box
        return None

    def read_part(self, part):
        comp = data.atlas()["comp"][part["k"]]
        lines = [w for w in self.words if self.owner(w["box"]) == part["id"]][:MAX_WORDS]
        pictures = [b for b in self.pieces["images"] if self.owner(b, 0.85) == part["id"]][:MAX_PICTURES]
        noun = comp["n"].lower()
        questions = {}
        for i, w in enumerate(lines):
            text = w["t"][:80].replace('"', "'")
            questions["w%d" % i] = {"type": "choice", "criteria": WORD, "instructions":
                                    'The picture shows a %s of a user interface. Which piece of it are the words "%s"?' % (noun, text)}
        for i, _ in enumerate(pictures):
            questions["i%d" % i] = {"type": "choice", "criteria": PICTURE, "instructions":
                                    "The picture shows a %s of a user interface. What is its %s picture, from top left?" % (noun, ORDINAL[i])}
        first_of_set = part["set"] is None or part is next(q for q in self.parts if q["set"] == part["set"])
        for facet, key, options in comp["f"]:
            if key and len(options) > 1 and first_of_set:
                questions[facet_key(facet)] = {"type": "choice", "instructions": "The picture shows a %s. %s: which one fits?" % (noun, facet),
                                               "criteria": {"o%d" % i: v or "none of these" for i, (v, _) in enumerate(options[:12])}}
        answers = self.decider.ask(cutout(self.image, part["b"]), questions) if questions else {}
        found = []
        for i, w in enumerate(lines):
            a = answers.get("w%d" % i)
            role = a["choice"] if a else "label"
            held = self.box_of_control(w["box"])
            found.append({"a": role, "b": held if held and role in BOXED_WORDS else w["box"], "i": w["box"], "t": w["t"],
                          "p": round(a["confidence"], 2) if a else 0})
        for i, box in enumerate(pictures):
            a = answers.get("i%d" % i)
            found.append({"a": a["choice"] if a else "image", "b": box, "t": "", "p": round(a["confidence"], 2) if a else 0})
        for box in self.pieces["signs"]:
            if self.owner(box, 0.9) == part["id"] and not any(intersection(box, z["b"]) > 0.5 * area(box) for z in found):
                ratio = (box[2] - box[0]) / max(1, box[3] - box[1])
                found.append({"a": "more" if ratio > 2.4 else "divider" if ratio < 0.12 else "icon", "b": box, "t": "", "p": 0.5})
        chosen = []
        for facet, key, options in comp["f"]:
            if key:
                a = answers.get(facet_key(facet))
                chosen.append((facet, options[int(a["choice"][1:])][0] if a else "", 1))
        part["ln"] = FACETS.name(chosen) if any(k.startswith("f__") for k in answers) else ""
        part["atoms"] = [z for z in found if z["a"] != "divider"]
        return part


def read_atoms(decider, image, words, pieces, parts, emit=lambda event: None):
    """Fills part['atoms'] and the layout of every part. The calls run at the same time."""
    reader = AtomReader(decider, image, words, pieces, parts)
    width, height = image.size
    with ThreadPoolExecutor(48) as pool:
        for part in pool.map(reader.read_part, parts):
            emit({"atoms": {"id": part["id"], "list": [{"a": z["a"], "box": to_share(z["b"], width, height)} for z in part["atoms"]]}})
    variants = data.atlas()["vars"]
    for part in parts:
        source = next((z for z in parts if z["set"] == part["set"] and z["ln"]), part) if part["set"] else part
        layout_id = "%s--%s" % (part["k"], AT.short(source["ln"] or ""))
        part["layout"] = layout_id if layout_id in variants else ""
        part["ln"] = source["ln"]
        part["layout_name"] = variants[layout_id]["n"] if layout_id in variants else source["ln"]
        if part.get("type"):                  # a type of the person's system names the layout itself
            part["layout"], part["layout_name"] = part["type"]["id"], part["type"]["name"]


def read_picture_atoms(decider, image, kind):
    """The atoms of a picture that shows ONE component of the given kind: the picture is the frame.
    Returns (atoms, layout name)."""
    from .pixels import parse
    from .words import read_words
    ws = read_words(image)
    pieces = parse.take(image, ws)
    part = {"id": 0, "k": kind, "b": [0.0, 0.0, float(image.size[0]), float(image.size[1])], "set": None, "atoms": [], "ln": ""}
    AtomReader(decider, image, ws, pieces, [part]).read_part(part)
    return part["atoms"], part["ln"]
