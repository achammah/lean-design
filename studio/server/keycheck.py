"""Try a key with the smallest decision request: one short text and one yes/no question (see the Decisions API guide)."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from .errors import StudioError

URL = "https://generativelanguage.googleapis.com/v1beta/decisions"
BODY = {"model": "gemini-decision-2", "input": "ok",
        "questions": {"k": {"type": "noul", "instructions": "Is the text the word ok?"}}}


def ask_model(key: str) -> bool:
    """True when the model answers with this key; False when it refuses the key. Raises OSError when it cannot be reached."""
    req = urllib.request.Request(URL, json.dumps(BODY).encode(), {"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return "answers" in json.load(r)
    except urllib.error.HTTPError as e:
        if e.code in (400, 401, 403):
            return False
        raise OSError(f"status {e.code}") from None
    except (urllib.error.URLError, TimeoutError, ValueError) as e:
        raise OSError("not reachable") from None


def check(key: str) -> None:
    """Returns when the model answers. Raises StudioError with a plain sentence otherwise. The key is never in the sentence."""
    if os.environ.get("LEAN_ENGINE", "").lower() == "fake" and os.environ.get("LEAN_KEYCHECK") != "model":  # the demo engine is forced: there is no model to ask, so a key of the right shape is accepted
        return
    try:
        ok = ask_model(key)
    except OSError:
        raise StudioError("The studio could not reach Gemini to try the key. Check the network and try again.", 502) from None
    if not ok:
        raise StudioError("Gemini did not accept this key. Check that you copied the whole key and that it is for the Gemini API.", 400)
