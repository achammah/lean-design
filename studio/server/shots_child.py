"""The worker of one picture of a site: it runs in a child process that shots.take starts fresh for that picture, in its own process group.

It reads three arguments (the normalised address, the budget in seconds, the file for the PNG), takes the picture with shots._work, and speaks
only the small protocol of shots.py on its standard output: lines `@@shots {json}` with a step ({"step": 3}), then one result, either
{"ok": 1, "cut": bool, "page_height": int} with the PNG in the file, or {"error": sentence, "status": int}. Nothing of a page is printed.
The parent stops this process and its group when the stated limit is passed or the picture is cancelled.
"""
from __future__ import annotations

import json
import os
import sys

from . import shots


def say(msg: dict) -> None:
    os.write(1, (shots.RESULT_MARK + json.dumps(msg) + "\n").encode())


def note(kind: str, value) -> None:
    """A line for the log of the server (level info or warning), or the number of the part of the picture that is being taken."""
    if kind == "part":
        say({"part": int(value)})
    else:
        say({"log": str(value), "level": kind})


def run(url: str, budget: float, out: str, guard=None, resolve=None, switches=frozenset()) -> None:
    """With no guard and no resolve (the way main calls it) every request of the page goes through netguard's check and pin.
    The stand-ins are for a test of this worker with a local page."""
    try:
        shot = shots._work(url, guard, resolve, budget, lambda n: say({"step": n}), None, lambda st: say({"stats": st}), note, switches)
        with open(out, "wb") as f:
            f.write(bytes(shot))
        say({"ok": 1, "cut": bool(shot.cut), "page_height": int(shot.page_height)})
    except shots.ShotError as e:
        say({"error": e.message, "status": e.status, "detail": e.detail})
    except Exception as e:  # noqa: BLE001  the library's own errors: a plain sentence, the detail goes to the log of the worker
        print(f"worker error: {type(e).__name__}: {e}", file=sys.stderr)
        say({"error": "The site could not be opened.", "status": 502, "detail": shots._detail(e)})


def main(argv: list[str]) -> int:
    url, budget, out = argv[1], float(argv[2]), argv[3]
    run(url, budget, out, switches=shots.parse_switches(argv[4]) if len(argv) > 4 else frozenset())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
