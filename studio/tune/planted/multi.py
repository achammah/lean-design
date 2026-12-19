"""Pages with a known number of planted faults at once: for each of 5 templates, 0, 1, 3, 6, 12 and 20 faults (nested: the 3 are the first 3 of the 6).

  .venv/bin/python -m tune.planted.multi     writes tune/planted/multi.json (the plan); then  node tune/planted/render_multi.js
The faults are taken in a fixed shuffled order, one for each rule, from the valid examples of the template; one that changes nothing is skipped when drawn."""
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATES = ["list", "record", "dashboard", "form", "settings"]
LEVELS = [0, 1, 3, 6, 12, 20]


def main():
    valid = json.loads((HERE / "examples-valid.json").read_text())
    full = {e["id"]: e for e in json.loads((HERE / "examples.json").read_text())}
    plan = []
    for t in TEMPLATES:
        mine = [full[e["id"]] for e in valid if e["template"] == t]
        rng = random.Random("multi-" + t)
        rng.shuffle(mine)
        seen, order = set(), []
        for e in mine:
            if e["rule"] not in seen:
                seen.add(e["rule"])
                order.append({k: e[k] for k in ("id", "rule", "fault", "params", "seed", "js")})
        plan.append({"template": t, "order": order})
        print(t, "distinct rules available:", len(order))
    (HERE / "multi.json").write_text(json.dumps({"levels": LEVELS, "plan": plan}, indent=1))


if __name__ == "__main__":
    main()
