"""The truth check of the examples: a fixed random sample, judged by a person who opens each picture.

    python -m examples.truth sample [--kept 30] [--broken 30] [--seed 1217] [--name truth] [--exclude-file truth.json]
    python -m examples.truth shares [--name truth]

sample  chooses the examples BEFORE anyone looks: KEPT kept and BROKEN broken examples, each of a different rule, by a
        fixed seed. It writes data/examples/<name>-sample.json (with the rule, its questions and the seen text) and,
        for each, data/examples/<name>/<n>.jpg: the picture with the marked parts drawn on it in red.
        With --exclude-file the rules already checked in that file are left out (a fresh second check).
shares  reads data/examples/<name>.json ({"judged": [{"n", "rule", "v", "pic", "judge": "true|false|unclear", "why"}]})
        and prints the share of true, false and unclear, overall, for kept, for broken, and the rules judged false."""
import argparse
import json
import random
from collections import Counter

from PIL import Image, ImageDraw

from . import HOME, INDEX

RED = (230, 20, 40)


def draw(pic_id, where, names, out):
    image = Image.open(HOME / "pic" / (pic_id + ".jpg")).convert("RGB")
    w, h = image.size
    pen = ImageDraw.Draw(image)
    width = max(3, w // 300)
    for n, box in enumerate(where):
        x0, y0, x1, y1 = box[0] * w, box[1] * h, box[2] * w, box[3] * h
        pen.rectangle([x0, y0, x1, y1], outline=RED, width=width)
        label = names[n] if n < len(names) else ""
        if label:
            top = y0 - 18 if y0 >= 18 else y1 + 2          # the label above the box, or below it at the top edge
            pen.rectangle([x0, top, x0 + 7 * len(label) + 8, top + 16], fill=RED)
            pen.text((x0 + 4, top + 2), label, fill=(255, 255, 255))
    image.save(out, "JPEG", quality=86)


def sample(kept=30, broken=30, seed=1217, name="truth", exclude_file=None):
    from engine.rules import all_rules
    entries = all_rules()
    index = json.loads(INDEX.read_text())
    skip = set()
    if exclude_file:
        skip = {x["rule"] for x in json.loads((HOME / exclude_file).read_text()).get("judged", [])}
    rng = random.Random(seed)
    rules = sorted(r for r in index["rules"] if r not in skip)
    rng.shuffle(rules)
    chosen, used = [], set()
    for v, n in (("broken", broken), ("kept", kept)):     # broken first: fewer rules have one
        got = 0
        for rule_id in rules:
            if got >= n:
                break
            items = index["rules"][rule_id].get(v, [])
            if rule_id in used or not items:
                continue
            example = rng.choice(items)
            used.add(rule_id)
            got += 1
            entry = entries.get(rule_id, {})
            chosen.append({"rule": rule_id, "v": v, "pic": example["pic"], "p": example["p"], "names": example["names"],
                           "where": example["where"], "seen": example["seen"], "yes": example["yes"],
                           "asks": [{"key": a["key"], "q": a["q"], "yes": a["yes"], "no": a["no"]} for a in entry.get("ask", [])]})
    folder = HOME / name
    folder.mkdir(parents=True, exist_ok=True)
    for n, x in enumerate(chosen, 1):
        x["n"] = n
        x["drawn"] = str(folder / ("%02d.jpg" % n))
        draw(x["pic"], x["where"], x["names"], x["drawn"])
    (HOME / (name + "-sample.json")).write_text(json.dumps({"seed": seed, "sample": chosen}, indent=1))
    print("%d chosen: %s" % (len(chosen), dict(Counter(x["v"] for x in chosen))))


def shares(name="truth"):
    judged = json.loads((HOME / (name + ".json")).read_text())["judged"]
    out = {}
    for group, rows in (("all", judged), ("kept", [x for x in judged if x["v"] == "kept"]), ("broken", [x for x in judged if x["v"] == "broken"])):
        c = Counter(x["judge"] for x in rows)
        out[group] = {k: c.get(k, 0) for k in ("true", "false", "unclear")}
        out[group]["share_true"] = round(100 * c.get("true", 0) / max(1, len(rows)), 1)
        out[group]["share_true_of_clear"] = round(100 * c.get("true", 0) / max(1, c.get("true", 0) + c.get("false", 0)), 1)
    out["false_rules"] = sorted({x["rule"] for x in judged if x["judge"] == "false"})
    print(json.dumps(out, indent=1))
    return out


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("what", choices=("sample", "shares"))
    parser.add_argument("--kept", type=int, default=30)
    parser.add_argument("--broken", type=int, default=30)
    parser.add_argument("--seed", type=int, default=1217)
    parser.add_argument("--name", default="truth")
    parser.add_argument("--exclude-file")
    args = parser.parse_args(argv)
    if args.what == "sample":
        sample(args.kept, args.broken, args.seed, args.name, args.exclude_file)
    else:
        shares(args.name)


if __name__ == "__main__":
    main()
