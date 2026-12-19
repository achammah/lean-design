"""The readings for the first page of the tool: data/examples/walk.json.

    python -m examples.walk [--n 40]

Chooses the best looking readings: real products only (no store pictures, no concepts), at least MIN_WIDTH px wide or a
phone screen, no browser bar (a web address in the top band) and no cookie notice; one per product, and varied in the
kind of screen and in colour (hue of the picture, dark or light). Each carries its picture, size, product, maker, page,
the boxes of its parts with their names, and the surest kept and broken marks of the index (examples/__init__.py)."""
import argparse
import colorsys
import json
import re
from collections import Counter

from PIL import Image, ImageStat

from . import HOME, _read

N = 40
MIN_WIDTH = 1200
MARKS = 4
CHANGES = 6
GOOD = 3
URL = re.compile(r"https?://|www\.|localhost|\b[\w-]+\.(com|dev|io|app|org|net|co)\b(/|$)", re.I)
COOKIE = re.compile(r"cookie", re.I)
REAL = ("real product",)
BARE = ("Waiting", "Nothing yet", "Loading", "Empty", "Error")


def colour_of(path):
    """('dark'|'light', hue bucket 0-5 or 'grey') of a picture."""
    with Image.open(path) as image:
        small = image.convert("RGB").resize((48, 48))
    r, g, b = (v / 255 for v in ImageStat.Stat(small).mean)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    sat = sorted(colorsys.rgb_to_hls(*(c / 255 for c in px))[2] for px in small.get_flattened_data())[-200]  # the colour of the accents
    return ("dark" if l < 0.45 else "light"), (int(h * 6) % 6 if s > 0.08 or sat > 0.35 else "grey")


def clean(record):
    """Why the picture is not clean, or None."""
    for e in record.get("elements", []):
        text = e.get("text") or ""
        if COOKIE.search(text):
            return "cookie notice"
        if e["box"][1] < 0.06 and URL.search(text):
            return "browser bar"
    return None


def marks_of(index, pid):
    out = {"kept": [], "broken": []}
    for rule_id, entry in index["rules"].items():
        for v in ("kept", "broken"):
            for x in entry.get(v, []):
                if x["pic"] == pid:
                    out[v].append({"rule": rule_id, "p": x["p"], "where": x["where"], "names": x["names"], "seen": x["seen"]})
    for v in out:
        out[v] = sorted(out[v], key=lambda m: -m["p"])[:MARKS]
    return out


def build(n=N):
    index = _read()
    candidates, left = [], Counter()
    for path in sorted((HOME / "read").glob("*.json")):
        record = json.loads(path.read_text())
        meta, a = record["meta"], record["assessment"]
        pic = HOME / "pic" / (record["id"] + ".jpg")
        if meta.get("nature") not in REAL or not pic.exists():
            left["not a real product screen"] += 1
            continue
        width = (meta.get("size") or a["size"])[0]
        if width < MIN_WIDTH and a.get("device") != "phone":
            left["narrower than %d px and not a phone" % MIN_WIDTH] += 1
            continue
        if a["screen"].get("name") in BARE or len(a["frames"]) < 6:
            left["a waiting, empty or bare screen"] += 1
            continue
        why = clean(record)
        if why:
            left[why] += 1
            continue
        marks = marks_of(index, record["id"])
        tone, hue = colour_of(pic)
        candidates.append({"record": record, "marks": marks, "tone": tone, "hue": hue,
                           "score": len(marks["kept"]) + 2 * len(marks["broken"]) + min(10, len(a["frames"])) / 5})
    chosen, products, screens, colours = [], set(), Counter(), Counter()
    while len(chosen) < n:
        best, key = None, None
        for c in candidates:
            if c.get("taken") or c["record"]["meta"].get("product") in products:
                continue
            screen = c["record"]["assessment"]["screen"]["id"]
            k = (-screens[screen], -colours[(c["tone"], c["hue"])], c["score"])
            if key is None or k > key:
                best, key = c, k
        if best is None:
            break
        best["taken"] = True
        record = best["record"]
        products.add(record["meta"].get("product"))
        screens[record["assessment"]["screen"]["id"]] += 1
        colours[(best["tone"], best["hue"])] += 1
        chosen.append(best)
    from engine import calibrate, data
    from .build import rule_entries, rule_states
    entries, weights = rule_entries(), {r: v["weight"] for r, v in data.rules().items()}
    try:
        aside = set(json.loads((HOME / "aside.json").read_text()).get("rules", []))
    except (OSError, ValueError):
        aside = set()
    out = []
    for c in chosen:
        record, a, meta = c["record"], c["record"]["assessment"], c["record"]["meta"]
        with Image.open(HOME / "pic" / (record["id"] + ".jpg")) as image:
            size = list(image.size)
        states = rule_states(record, entries)
        scored = {}
        for rule_id, st in states.items():
            px = [[b[0] * size[0], b[1] * size[1], b[2] * size[0], b[3] * size[1]] for b in st["where"]]
            scored[rule_id] = {"v": st["v"], "p": st["p_broken"], "w": weights.get(rule_id, 2),
                               "place": calibrate.main_part_weight(px, size)}
        page = calibrate.page_score(scored)
        counted = set(calibrate.model()["rule_intercepts"]) - set(calibrate.model()["set_aside"])
        broken = sorted((r for r, st in states.items() if st["v"] == "broken" and r not in aside and st["where"] and r in counted),
                        key=lambda r: (-states[r]["p_broken"], r))
        changes = [{"title": states[r]["title"], "rule": r, "points": round(page["points"].get(r, 0.0), 1), "where": states[r]["where"]}
                   for r in broken[:CHANGES]]
        kept = sorted((r for r, st in states.items() if st["v"] == "kept" and r not in aside and st["where"]),
                      key=lambda r: (states[r]["p_broken"], r))
        good = [{"title": (entries[r].get("kept") or states[r]["title"])[:60], "rule": r, "where": states[r]["where"]} for r in kept[:GOOD]]
        out.append({"id": record["id"], "pic": "/api/examples/%s.jpg" % record["id"], "size": size,
                    "product": meta.get("product", ""), "maker": meta.get("maker", ""), "source": meta.get("source", ""),
                    "page": meta.get("page", ""), "screen": a["screen"].get("name"), "score": round(page["score"], 1),
                    "boxes": [{"name": f["name"], "box": f["box"]} for f in a["frames"]],
                    "changes": changes, "good": good})
    walk = {"items": out, "count": len(out), "left_out": dict(left)}
    tmp = HOME / "walk.tmp"
    tmp.write_text(json.dumps(walk, indent=1))
    tmp.replace(HOME / "walk.json")
    print("walk: %d readings; left out %s; colours %s" % (len(out), dict(left), dict(colours)))
    return walk


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=N)
    build(parser.parse_args().n)


if __name__ == "__main__":
    main()
