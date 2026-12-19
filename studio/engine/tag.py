"""python -m engine.tag picture.png [--out screen.json] [--page-width 1440] [--drawn drawn.jpg]

Reads one picture as far as the tagged screen: boxes, names, atoms, measures. No verdict. Writes the screen as JSON
(`screen.json`, loadable with Screen.from_dict), a sidecar `screen.meta.json` (how sure the unit is) and the picture
with the boxes and their names drawn on it."""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import tagging
from .perceive import perceive

COLOURS = {"organism": "#e11d48", "molecule": "#2563eb", "atom": "#059669"}


def draw_names(picture, screen, labels=True):
    canvas = picture.convert("RGB").copy()
    pen = ImageDraw.Draw(canvas)
    unit = screen.unit
    font = ImageFont.load_default(size=max(9, canvas.size[0] // 160))
    for e in screen.elements:
        b = [v * unit for v in e.box]
        b = [min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])]   # a part tagged upside down (a box of height -0.1 px) must not stop the reading
        colour = COLOURS.get(e.level, "#888888")
        pen.rectangle(b, outline=colour, width=1 if e.level == "atom" else 2)
        if labels and e.level != "atom":
            tag = e.id
            box = pen.textbbox((b[0] + 2, b[1] + 1), tag, font=font)
            pen.rectangle([box[0] - 1, box[1] - 1, box[2] + 1, box[3] + 1], fill=colour)
            pen.text((b[0] + 2, b[1] + 1), tag, fill="white", font=font)
    return canvas


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m engine.tag")
    ap.add_argument("picture")
    ap.add_argument("--out")
    ap.add_argument("--page-width", type=float, default=None)
    ap.add_argument("--drawn")
    args = ap.parse_args(argv)
    seen = perceive(Image.open(args.picture))
    screen = tagging.tag(seen.picture, seen.parts, seen.words, seen.pieces, seen.layout, args.page_width)
    out = Path(args.out or Path(args.picture).stem + ".screen.json")
    out.write_text(json.dumps(screen.as_dict(), ensure_ascii=False, indent=1))
    unit, sure, how = screen.unit_info
    meta = {"picture": str(args.picture), "unit": unit, "unit_sure": sure, "unit_how": how, "elements": len(screen.elements),
            "cost": round(seen.decider.dollars, 4)}
    out.with_suffix(".meta.json").write_text(json.dumps(meta, indent=1))
    draw_names(seen.picture, screen).save(args.drawn or out.with_suffix(".drawn.jpg"), quality=88)
    print("wrote %s: %d elements, unit %.3f (sure %.2f, %s), $%.3f" % (out, len(screen.elements), unit, sure, how, seen.decider.dollars))
    return 0


if __name__ == "__main__":
    sys.exit(main())
