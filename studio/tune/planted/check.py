"""Checks the planted examples: the fault changed elements, the picture differs from its clean twin, the touched names exist in the tagged screen.
Writes tune/planted/examples-valid.json (the examples that pass) and prints the ones that do not, with the reason."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

from engine import data

HERE = Path(__file__).resolve().parent
PICS = HERE / "pics"
MIN_SHARE = 0.0002       # share of picture pixels that differ by more than 8 grey levels


def main():
    examples = json.loads((HERE / "examples.json").read_text())
    valid, bad = [], []
    for ex in examples:
        label = json.loads((HERE / "labels" / (ex["id"] + ".json")).read_text())
        screen = json.loads((PICS / (ex["id"] + "-wrong.json")).read_text())
        ids = {e["id"] for e in screen["elements"]}
        a = np.asarray(Image.open(PICS / (ex["id"] + "-wrong.png")).convert("RGB"), dtype=int)
        b = np.asarray(Image.open(PICS / (ex["id"] + "-right.png")).convert("RGB"), dtype=int)
        share = float((np.abs(a - b).max(axis=2) > 8).mean()) if a.shape == b.shape else 1.0
        reason = None
        if ex["rule"] not in data.rules():
            reason = "the rule %s is not in the library of this moment" % ex["rule"]
        elif not label["changed"]:
            reason = "the fault changed nothing"
        elif not label["touched"]:
            reason = "no touched element has a name in the tagged screen"
        elif not set(label["touched"]) <= ids:
            reason = "a touched name is not in the tagged screen"
        elif share < MIN_SHARE:
            reason = "the picture does not differ (share %.5f)" % share
        (bad if reason else valid).append({**ex, "diff": round(share, 5), "touched": label["touched"], "reason": reason})
    (HERE / "examples-valid.json").write_text(json.dumps([{k: v for k, v in e.items() if k != "js"} for e in valid], indent=1))
    print("valid %d of %d" % (len(valid), len(examples)))
    for e in bad:
        print("  not valid:", e["id"], "-", e["reason"])
    from collections import Counter
    print("faults with a valid example:", len({e["fault"] for e in valid}), "templates:", len({e["template"] for e in valid}), "rules:", len({e["rule"] for e in valid}))
    print("touched per example: min %d median %d max %d" % (min(len(e["touched"]) for e in valid), sorted(len(e["touched"]) for e in valid)[len(valid) // 2], max(len(e["touched"]) for e in valid)))
    print(Counter(e["template"] for e in valid))


if __name__ == "__main__":
    main()
