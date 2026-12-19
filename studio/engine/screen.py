"""The questions about the whole picture: device, kind of picture, the job of the screen, its frame, its
arrangement, and five marks. One call to Decision 2."""
from . import data
from .pixels import findings

DEVICE = {"desktop": "a wide window or a website on a computer", "phone": "a phone screen",
          "tablet": "a tablet screen", "other": "a watch, a television, a car, a paper"}
WHOLE = {"screen": "a whole screen of an app", "site": "a whole page of a website that presents something",
         "part": "one component or a part of a screen"}
MARK_LABELS = {"bar": "Against the best of its category", "clear": "How fast a stranger understands it",
               "order": "Order of importance", "calm": "Calm", "craft": "Craft of spacing, type and contrast"}


def questions():
    q = {
        "device": {"type": "choice", "instructions": "On which device does this design run?", "criteria": DEVICE},
        "whole": {"type": "choice", "instructions": "What does the picture show?", "criteria": WHOLE},
        "screen": {"type": "choice", "instructions": "What is this screen or page for? Choose its job.",
                   "criteria": data.choice_options(data.templates("pages", "sites", "special"))},
        "frame": {"type": "choice", "instructions": "Which frame does this screen have: what stays in place while the content changes?",
                  "criteria": data.choice_options(data.templates("frames"))},
        "arrangement": {"type": "choice", "instructions": "How do the blocks of content share the area beside the menu?",
                        "criteria": data.choice_options(data.templates("arrangements"))},
    }
    for key, (text, levels) in findings.SCORES.items():
        q[key] = {"type": "score", "instructions": text, "criteria": levels}
    return q


def named(answer):
    """[template id, name, class name, probability] of the three most probable templates."""
    out = []
    if not answer:
        return out
    for key, p in sorted(answer["probabilities"].items(), key=lambda kv: -kv[1])[:3]:
        template = data.template_by_key(key)
        if template:
            out.append([template["i"], template["n"], template.get("fn", ""), round(p, 3)])
    return out


def read_screen(decider, picture):
    """Returns (layout, marks). layout has device and whole as (name, p) and three lists of templates."""
    answers = decider.ask(picture, questions())
    if "device" not in answers:
        return None, None

    def best(key):
        probabilities = answers[key]["probabilities"]
        name = max(probabilities, key=probabilities.get)
        return (name, round(probabilities[name], 3))

    layout = {"device": best("device"), "whole": best("whole"), "screen": named(answers.get("screen")),
              "frame": named(answers.get("frame")), "arrangement": named(answers.get("arrangement"))}
    marks = {}
    for key, (_, levels) in findings.SCORES.items():
        if key in answers:
            value = round(answers[key]["score"], 2)
            marks[key] = {"v": value, "of": len(levels) - 1,
                          "word": levels[min(len(levels) - 1, max(0, int(round(value))))],
                          "label": MARK_LABELS[key]}
    return layout, marks


def as_choice(entry):
    """A contract object {id, name, p} from one named() entry."""
    return {"id": entry[0], "name": entry[1], "p": entry[3], "svg": data.template_svgs().get(entry[0], "")} if entry else None
