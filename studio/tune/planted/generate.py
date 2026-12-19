"""Chooses the planted examples: for each fault, the templates that have what it needs. Writes tune/planted/examples.json.

  .venv/bin/python -m tune.planted.generate [--per-fault 7]
Then: node tune/planted/render_pages.js   (draws the clean pages and every planted page, writes pages/, pics/, labels)."""
import argparse
import json
import random
import re
from pathlib import Path

from .faults import FAULTS
from .templates import TEMPLATES, write_all

HERE = Path(__file__).resolve().parent


def roles_of(html):
    out = set()
    for m in re.finditer(r'data-role="([^"]+)"', html):
        out.update(m.group(1).split())
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-fault", type=int, default=9)
    ap.add_argument("--per-fault-new", type=int, default=8, help="templates for each fault of the second batch (faults2.py)")
    args = ap.parse_args(argv)
    write_all()
    roles = {n: roles_of((HERE / "templates" / (n + ".html")).read_text()) for n in TEMPLATES}
    examples = []
    for f in FAULTS:
        eligible = [n for n in TEMPLATES if set(f.get("needs", [])) <= roles[n] and (not f.get("any") or set(f["any"]) & roles[n])]
        rng = random.Random("pick-" + f["name"])
        rng.shuffle(eligible)
        for n in eligible[:(args.per_fault_new if f.get("batch") == 2 else args.per_fault)]:
            r = random.Random("%s-%s" % (f["name"], n))
            examples.append({"id": "%s_%s_%s" % (f["rule"], f["name"], n), "template": n, "fault": f["name"], "rule": f["rule"],
                             "params": f["params"](r), "seed": r.randrange(1 << 30), "js": f["js"]})
    (HERE / "examples.json").write_text(json.dumps(examples, indent=1))
    print("%d faults, %d candidate examples, %d templates" % (len(FAULTS), len(examples), len(TEMPLATES)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
