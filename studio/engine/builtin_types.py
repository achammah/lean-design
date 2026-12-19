"""The built-in types of the `lean` system: the layouts of the components (1298) and the layout templates (488).

`types(level=None)` returns [{"id", "system", "level", "name", "kind", "line", "note", "picture", "extends", "svg", "count"}].
The drawings are made on first use and kept, so the second call is fast."""
from functools import lru_cache

from . import data
from .layout import line_svg

TEMPLATE_LEVEL = {"pages": "page", "sites": "page"}      # other template groups are templates
LEVEL_OF_PLURAL = {"templates": "template", "organisms": "organism", "molecules": "molecule", "atoms": "atom", "pages": "page"}


@lru_cache(maxsize=1)
def all_types():
    atlas = data.atlas()
    out = []
    for key, v in atlas["vars"].items():
        comp = atlas["comp"].get(v["k"])
        out.append({"id": key, "system": "lean", "level": comp["l"] if comp else "organism", "name": v["n"], "kind": v["k"],
                    "line": v["l"], "note": "", "picture": None, "extends": None, "count": v.get("c", 0)})
    svgs = data.template_svgs()
    for t in atlas["tpl"]:
        level = TEMPLATE_LEVEL.get(t["p"]) or LEVEL_OF_PLURAL.get(t["l"], "template")
        out.append({"id": t["i"], "system": "lean", "level": level, "name": t["n"], "kind": t["p"], "line": "",
                    "note": t["w"], "picture": None, "extends": None, "count": t.get("sc", 0), "_svg": svgs.get(t["i"], "")})
    return out


def types(level=None):
    result = []
    for t in all_types():
        if level and t["level"] != level:
            continue
        item = {k: v for k, v in t.items() if k != "_svg"}
        item["svg"] = t["_svg"] if "_svg" in t else line_svg(t["line"], t["kind"])
        result.append(item)
    return result


def level_counts():
    counts = {}
    for t in all_types():
        counts[t["level"]] = counts.get(t["level"], 0) + 1
    return counts
