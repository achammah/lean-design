"""Builds a tagged screen and a decision again from a saved Assessment and its picture: no model call.

    screen_from_result(result, picture) -> (Screen, parts)      the frames and atoms of the result are measured again on the picture
    decision_from_result(result, screen) -> Decision            the saved verdicts (yes, cut, real) with the facts run on the screen

For tests and for reading an assessment again after the words of the changes change."""
from . import decide, tagging
from .boxes import to_pixels
from .tagged import Fact  # noqa: F401


def screen_from_result(result, picture):
    width, height = picture.size
    parts, words = [], []
    for f in result["frames"]:
        atoms = []
        for a in f["atoms"]:
            box = to_pixels(a["box"], width, height)
            atoms.append({"a": a["kind"], "b": box, "i": box, "t": a["text"], "p": a["p"]})
            if a["text"]:
                words.append({"t": a["text"], "c": 1.0, "box": box})
        parts.append({"id": f["id"], "k": f["kind"], "name": f["name"], "b": to_pixels(f["box"], width, height), "p": f["p"], "set": f["set"],
                      "type": None, "level": f["level"], "parent": f["parent"], "layout_name": f["layout_name"], "ln": "", "atoms": atoms, "found": f["found"]})
    layout = {"device": (result["device"], 1.0), "screen": [[(result["screen"] or {}).get("id", ""), (result["screen"] or {}).get("name", ""), "", 1.0]],
              "frame": [["", (result["frame"] or {}).get("name", ""), "", 1.0]], "arrangement": [["", (result["arrangement"] or {}).get("name", ""), "", 1.0]]}
    pieces = {"images": [], "signs": [], "boxes": [], "bars": []}
    screen = tagging.tag(picture, parts, words, pieces, layout, page_width=width / result["unit"]["value"] if result.get("unit") else None)
    return screen, parts


def decision_from_result(result, screen):
    """The verdicts as saved: `real` is rebuilt from `yes` (yes = 1 - p) when the file has none."""
    verdicts = {}
    entries = decide.all_rules()
    for rule_id, v in result["verdicts"].items():
        real = v.get("real") or ({k: round(1 - y, 4) for k, y in v["yes"].items()} if v.get("yes") and v.get("cut") else {})
        entry = entries.get(rule_id)
        facts = decide.facts_text(entry, screen)[1] if entry and entry.get("seen") == "still" else []
        verdicts[rule_id] = {"v": v["v"], "p": v["p"], "yes": v.get("yes", {}), "cut": v.get("cut", {}), "facts": facts, "real": real,
                             **({k: v[k] for k in ("disqualifying", "figure", "limit", "unit", "measure", "at", "box", "say", "do", "zone") if k in v} if (v.get("disqualifying") or v.get("zone")) else {})}
    places = {"%s.%s" % (r, k): [(i, 1.0) for i in ids] for r, v in result["verdicts"].items() for k, ids in (v.get("places") or {}).items()}     # the places the model marked, when the reading saved them
    return decide.Decision(verdicts=verdicts, places=places)
