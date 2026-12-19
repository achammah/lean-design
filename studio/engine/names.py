"""Names every frame with Decision 2, from the cut-out with its surroundings and a pink frame round it.

Measured on 150 hand-named components: the cut-out alone, 104 right of 150;
the cut-out with its surroundings and the pink frame, 110 right. So the second way is used.
One call per frame (one picture each), all calls at the same time. The same question lets Decision 2 say
"none of these": a frame that is no component is dropped."""
from concurrent.futures import ThreadPoolExecutor

from PIL import ImageDraw

from . import data, systems

NONE = "none"
GROUND_SHARE = 0.4          # a media box over more of the picture than this is the ground of the screen
SAME_KIND_OVERLAP = 0.6      # two frames of one kind that overlap more than this are one frame: the surer stays
MIN_P = 0.15
INSTRUCTIONS = ("A pink frame stands round one part of this user interface. "
                "Which component is the part inside the pink frame, taken as a whole?")
NONE_TEXT = "None of these: the frame holds no component of a user interface, only a stray line, half a part, or empty ground."


def near(image, box):
    """The frame in its surroundings, with a pink frame on it, sized for the model."""
    width, height = image.size
    margin = 0.45 * max(box[2] - box[0], box[3] - box[1]) + 0.02 * width
    crop_box = [int(max(0, box[0] - margin)), int(max(0, box[1] - margin)),
                int(min(width, box[2] + margin)), int(min(height, box[3] + margin))]
    crop = image.crop(crop_box)
    pen = ImageDraw.Draw(crop)
    line = max(3, (crop_box[2] - crop_box[0]) // 300)
    pen.rectangle([box[0] - crop_box[0] - line, box[1] - crop_box[1] - line,
                   box[2] - crop_box[0] + line, box[3] - crop_box[1] + line], outline="#ff00aa", width=line)
    zoom = min(1400 / max(crop.size), max(1, 360 / max(1, min(crop.size))))
    if abs(zoom - 1) > 0.02:
        crop = crop.resize((max(8, int(crop.size[0] * zoom)), max(8, int(crop.size[1] * zoom))))
    return crop


def kind_question(system):
    criteria = {key: "%s. %s" % (c["n"], c["w"]) for key, c in data.atlas()["comp"].items()}
    extra = systems.naming_options(system)
    for key, t in extra.items():
        criteria[key] = systems.describe(t)
    criteria[NONE] = NONE_TEXT
    return {"type": "choice", "instructions": INSTRUCTIONS, "criteria": criteria}, extra


def read_name(answer, extra):
    """(kind, system type or None, probability) from one answer, or None when the frame is no component."""
    if not answer:
        return None
    probabilities = answer["probabilities"]
    best = max(probabilities, key=probabilities.get)
    if best == NONE or probabilities[best] < MIN_P:
        return None
    if best in extra:
        t = extra[best]
        return t.get("kind") or t.get("extends") or "card", t, probabilities[best]
    return best, None, probabilities[best]


def name_frames(decider, image, parts, system="lean", emit=lambda event: None):
    """Sets p['k'], p['p'], p['type'] on every part and returns the parts that are components."""
    question, extra = kind_question(system)

    ground = lambda part: part.get("screen") or part["g"] == "media" and (part["b"][2] - part["b"][0]) * (part["b"][3] - part["b"][1]) > GROUND_SHARE * image.size[0] * image.size[1]

    def one(part):
        if ground(part):          # a film behind the page: the frame is nearly the whole picture, so no question about a component can tell; it stays media
            return part, ("media", None, part["found"]), True
        answers = decider.ask(near(image, part["b"]), {"kind": question})
        return part, read_name(answers.get("kind"), extra), "kind" in answers

    kept = []
    with ThreadPoolExecutor(48) as pool:
        for part, result, answered in pool.map(one, parts):
            if not answered:                      # the call failed: keep the finder's name rather than lose the frame
                part["p"] = round(part["found"], 3)
                kept.append(part)
            elif result:
                part["k"], part["type"], probability = result
                part["p"] = round(probability, 3)
                kept.append(part)
            elif part.get("by") == "words":              # no word is without a part: a box made for words stays a plain text block
                part["k"], part["type"], part["p"] = "text-block", None, 0.3
                kept.append(part)
    # one box, one name: of two frames on one box with one name the surer stays
    kept.sort(key=lambda part: -part["p"])
    final = []
    from .boxes import iou
    for part in kept:
        if not any(part["k"] == other["k"] and iou(part["b"], other["b"]) > SAME_KIND_OVERLAP for other in final):
            final.append(part)
    return final


TWIN_CLEAR = 0.25            # nested twins whose scores differ by this much: the surer one is the whole part, no question
TWIN_INSTRUCTIONS = ("Two frames are drawn on this user interface: a pink one and a blue one inside it. Both claim to be the same component, "
                     "a %s. Which frame is the whole component?")


def twin_picture(image, outer, inner):
    from PIL import ImageDraw
    width, height = image.size
    margin = 0.1 * max(outer[2] - outer[0], outer[3] - outer[1]) + 0.02 * width
    box = [int(max(0, outer[0] - margin)), int(max(0, outer[1] - margin)), int(min(width, outer[2] + margin)), int(min(height, outer[3] + margin))]
    crop = image.crop(box)
    pen = ImageDraw.Draw(crop)
    line = max(2, (box[2] - box[0]) // 300)
    for b, colour in ((outer, "#ff00aa"), (inner, "#0066ff")):
        pen.rectangle([b[0] - box[0], b[1] - box[1], b[2] - box[0], b[3] - box[1]], outline=colour, width=line)
    zoom = min(1400 / max(crop.size), max(1, 360 / max(1, min(crop.size))))
    return crop.resize((max(8, int(crop.size[0] * zoom)), max(8, int(crop.size[1] * zoom)))) if abs(zoom - 1) > 0.02 else crop


def settle_twins(decider, image, parts):
    """Nested parts of one kind (tree.twins): the decision model says which of the two is the whole part; the other goes.
    A failed call leaves the pair to framing.merge_nested_same_kind (the surer stays)."""
    from . import tree
    pairs = tree.twins([{"kind": p["k"], "box": p["b"]} for p in parts])
    if not pairs:
        return parts
    sure = [pair for pair in pairs if abs(parts[pair[0]]["p"] - parts[pair[1]]["p"]) >= TWIN_CLEAR]     # a clear lead decides without a call
    pairs = [pair for pair in pairs if pair not in sure]
    gone = {(parts[j] if parts[i]["p"] >= parts[j]["p"] else parts[i])["id"] for i, j in sure}

    def ask(pair):
        outer, inner = parts[pair[0]], parts[pair[1]]
        question = {"type": "choice", "instructions": TWIN_INSTRUCTIONS % data.atlas()["comp"][outer["k"]]["n"].lower(),
                    "criteria": {"pink": "The pink frame, the larger one, is the whole component.",
                                 "blue": "The blue frame, the smaller one, is the whole component."}}
        answer = decider.ask(twin_picture(image, outer["b"], inner["b"]), {"twin": question}).get("twin")
        return pair, (answer or {}).get("choice")

    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(ask, pairs))
    for (i, j), choice in results:
        if choice == "pink":
            gone.add(parts[j]["id"])
        elif choice == "blue":
            gone.add(parts[i]["id"])
    return [p for p in parts if p["id"] not in gone]


MEDIA_QUESTION = {"type": "choice", "instructions": "The pink frame holds a picture or a film. What is it?",
                  "criteria": {"photo": "A photo of people, places or things.", "film": "A film or a still from a film.",
                               "illustration": "An illustration, a drawing or a 3D picture.",
                               "screenshot": "A screenshot of a product or an app.", "chart": "A chart of data.", "map": "A map."}}
MEDIA_NAME = "Film or photo"
SCREEN_NAME = "Picture of a screen"


def read_media(decider, image, parts):
    """One question for each part named media: photo or film, illustration, screenshot, chart or map. A chart or a map is named so;
    the rest stays one part, "Film or photo", the ground of the text that lies on it. part['media'] keeps the answer."""
    media = [p for p in parts if p["k"] == "media" and not p.get("screen")]         # a picture of a screen is named already

    def one(part):
        answer = decider.ask(near(image, part["b"]), {"media": MEDIA_QUESTION}).get("media")
        return part, answer

    with ThreadPoolExecutor(8) as pool:
        for part, answer in pool.map(one, media):
            if not answer:
                continue
            choice = answer["choice"]
            part["media"] = choice
            if choice in ("chart", "map") and answer["probabilities"].get(choice, 0) >= 0.6:
                part["k"], part["p"] = choice, round(answer["probabilities"][choice], 3)
    return parts
