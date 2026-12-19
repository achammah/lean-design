"""python -m engine.cli <picture> [--out FILE] [--system SLUG] [--writer MODEL] [--frames FILE.json] [--quiet]

Reads one screenshot and writes its Assessment as JSON. --frames takes a JSON list of {"kind", "box"} with boxes as
shares of the picture, and uses it instead of the YOLO model (for tests and for frames made by hand)."""
import argparse
import json
import sys
import time
from pathlib import Path

from PIL import Image

from . import pipeline as assess_module
from .boxes import to_pixels


def finder_from_file(path):
    listed = json.loads(Path(path).read_text())

    def finder(image):
        width, height = image.size
        return [{"kind": f["kind"], "box": to_pixels(f["box"], width, height), "p": f.get("p", 0.9)} for f in listed]
    return finder


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m engine.cli", description="Assess one screenshot.")
    parser.add_argument("picture")
    parser.add_argument("--out", help="where to write the Assessment (default: <picture name>.assessment.json here)")
    parser.add_argument("--system", default="lean")
    parser.add_argument("--writer", default=None, help="a Gemini text model id that rewrites the improvement texts")
    parser.add_argument("--page-width", type=float, default=None, help="the width of the page in CSS px, when known")
    parser.add_argument("--frames", default=None, help="JSON list of {kind, box in shares}: used instead of the YOLO model")
    parser.add_argument("--quiet", action="store_true", help="do not print the events while the picture is read")
    args = parser.parse_args(argv)

    image = Image.open(args.picture)
    started = time.time()

    def emit(event):
        if not args.quiet:
            name = next(iter(event))
            print("%5.1f s  %s" % (time.time() - started, name), flush=True)

    finder = finder_from_file(args.frames) if args.frames else None
    try:
        result = assess_module.assess(image, emit, system=args.system, writer=args.writer, finder=finder, page_width=args.page_width)
    except (assess_module.AssessError, FileNotFoundError) as error:
        print("error:", error, file=sys.stderr)
        return 1
    out = Path(args.out) if args.out else Path(Path(args.picture).stem + ".assessment.json")
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote %s" % out)
    print("frames %d · improvements %d · score %s · %.1f s · $%.3f"
          % (len(result["frames"]), len(result["improvements"]), result["score"], result["seconds"], result["cost"]))
    print("tally", result["tally"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
