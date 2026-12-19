"""What stands on the screen, asked once: a chart, a table, tabs, a form, an assistant, a diagram, a list with actions.

A rule about a chart is asked only where a chart stands (engine/data/scope.json, column `things`). The answer comes from one request of
yes/no questions on the picture, joined with the named parts: a thing is present when its question gets 0.5 or more, or when a part of its
kind is named and the question gets 0.3 or more. `figures` comes from the words: two figures or more on the screen."""
import re

from .vision import jpeg_base64

THINGS = {
    "chart": ({"chart", "plot-line", "plot-bars", "plot-area", "plot-ring", "plot-heat", "plot-hbars", "plot-stack", "plot-spark"},
              "Is there a chart or graph of data on this screen, drawn with lines, bars or areas?"),
    "table": ({"table"}, "Is there a table with rows and columns of values?"),
    "tabs": ({"tabs", "tab"}, "Are there tabs that switch between views?"),
    "assistant": ({"conversation", "composer"}, "Is there an assistant or chat that writes answers to the person?"),
    "form": ({"form", "field", "input", "textarea", "select"}, "Is there a form with fields that a person fills in?"),
    "diagram": ({"diagram"}, "Is there a diagram of boxes and lines, such as a flow or a tree?"),
    "list": ({"list", "list-item", "card-grid"}, "Is there a list of items that each have actions?"),
}
FIGURE = re.compile(r"\d")


def questions():
    return {"has_" + k: {"type": "noul", "instructions": q} for k, (_, q) in THINGS.items()}


def ask(decider, picture):
    """{thing: probability that it stands on the screen}; empty when the call fails."""
    inputs = [{"type": "image", "mime_type": "image/jpeg", "data": jpeg_base64(picture, 80)}]
    from .decide import request
    answers = request(decider, inputs, questions())
    return {k: float(answers["has_" + k]["noul"]) for k in THINGS if answers.get("has_" + k) and "noul" in answers["has_" + k]}


def present(probabilities, parts, words):
    """The set of things that stand on the screen (see the top of the file). A failed question leaves a thing unknown: it is present."""
    kinds = {p["k"] for p in parts} | {a["a"] for p in parts for a in p.get("atoms", [])}
    out = set()
    for thing, (named, _) in THINGS.items():
        p = probabilities.get(thing)
        if p is None or p >= 0.5 or (p >= 0.3 and kinds & named):
            out.add(thing)
    if sum(1 for w in words if FIGURE.search(w["t"])) >= 2:
        out.add("figures")
    return out
