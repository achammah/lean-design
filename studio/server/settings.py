from __future__ import annotations

import json
import os
import threading

from . import config, systems
from .errors import StudioError

DEFAULTS = {"names_model": "gemini-decision-2", "writer": None, "system": "lean"}
_lock = threading.Lock()


def _file():
    config.data_dir().mkdir(parents=True, exist_ok=True)
    return config.data_dir() / "settings.json"


def get() -> dict:
    try:
        saved = json.loads(_file().read_text())
    except (OSError, ValueError):
        saved = {}
    return {**DEFAULTS, **{k: v for k, v in saved.items() if k in DEFAULTS}}


def put(body: dict) -> dict:
    if not isinstance(body, dict):
        raise StudioError("Send the settings as a JSON object.", 400)
    unknown = [k for k in body if k not in DEFAULTS]
    if unknown:
        raise StudioError(f"These settings do not exist: {', '.join(sorted(map(str, unknown)))}. Allowed: {', '.join(DEFAULTS)}. Keys are set in the environment, never here.", 400)
    new = {**get()}
    for k, v in body.items():
        if k == "system" and not (isinstance(v, str) and systems.exists(v)):
            raise StudioError("That system does not exist. List them with GET /api/systems.", 400)
        if k in ("names_model", "writer") and v is not None and not (isinstance(v, str) and 0 < len(v) <= 80):
            raise StudioError(f"The setting '{k}' is the name of a model (1 to 80 characters), or null.", 400)
        new[k] = v
    with _lock:
        tmp = _file().with_name("settings.json.tmp")
        tmp.write_text(json.dumps(new, indent=1))
        os.replace(tmp, _file())
    return new
