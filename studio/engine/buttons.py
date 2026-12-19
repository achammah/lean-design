"""Button, label or switch: the decision model decides where the naming and the check on the picture disagree.

The naming step called a part a button; `consolidate.button_like` (a check on the part's own measures) says it is not (a short capital word with no
ground, two touching boxes). For each such part ONE question goes into one request, with the cut-out of its row and the part framed:
"Can a person press this to do something, or is it a label that only says something?" The answer decides (`screen.button_answers`);
`button_like` stays the fallback when the model does not answer."""
from PIL import ImageDraw

from . import consolidate
from .vision import jpeg_base64

CHOICES = {"button": "A button: a person presses it to do something.",
           "label": "A label or a tag: it only says something, nothing happens when it is pressed.",
           "switch": "One choice of a switch or a set of choices: pressing it picks that choice."}
MAX_PARTS = 24


def disputed(screen):
    """The parts that the naming calls buttons and the check does not."""
    return [e for e in screen.elements if e.kind in consolidate.BUTTON_KINDS and e.text and not consolidate.button_like(screen, e)][:MAX_PARTS]


def cutout(picture, screen, e):
    holder = screen.get(e.parent) if e.parent else None
    box = holder.box if holder is not None and holder.w * holder.h < 0.35 * screen.width * screen.height else e.box
    u = screen.unit
    m = 0.15 * max(box[2] - box[0], box[3] - box[1]) * u + 6
    x0, y0, x1, y1 = [v * u for v in box]
    crop = picture.crop([int(max(0, x0 - m)), int(max(0, y0 - m)), int(min(picture.size[0], x1 + m)), int(min(picture.size[1], y1 + m))])
    pen = ImageDraw.Draw(crop)
    b = [e.box[0] * u - max(0, x0 - m) - 2, e.box[1] * u - max(0, y0 - m) - 2, e.box[2] * u - max(0, x0 - m) + 2, e.box[3] * u - max(0, y0 - m) + 2]
    pen.rectangle(b, outline="#ff00aa", width=max(2, crop.size[0] // 300))
    zoom = min(1100 / max(crop.size), max(1.0, 360 / max(1, min(crop.size))))
    return crop.resize((max(8, int(crop.size[0] * zoom)), max(8, int(crop.size[1] * zoom)))) if abs(zoom - 1) > 0.05 else crop


def ask(decider, picture, screen):
    """{element id: {"button": p, "label": p, "switch": p}} for the disputed parts; {} when there are none or the call fails."""
    parts = disputed(screen)
    if not parts:
        return {}
    from .decide import request
    inputs, questions = [], {}
    for n, e in enumerate(parts, 1):
        inputs += [{"type": "text", "text": "Picture %d: a row of a screen with one part framed in pink (the words “%s”)." % (n, e.text[:30])},
                   {"type": "image", "mime_type": "image/jpeg", "data": jpeg_base64(cutout(picture, screen, e), 85)}]
        questions["b%d" % n] = {"type": "choice", "criteria": CHOICES, "instructions":
                                "In picture %d, can a person press the part in the pink frame to do something, or is it a label that only says something?" % n}
    answers = request(decider, inputs, questions)
    out = {}
    for n, e in enumerate(parts, 1):
        a = answers.get("b%d" % n)
        if a:
            out[e.id] = {k: a["probabilities"].get(k, 0.0) for k in CHOICES}
    return out
