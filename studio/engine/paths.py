"""Where things live. Every path comes from STUDIO_HOME, never from a fixed folder of a person."""
import contextvars
import os
from pathlib import Path

ENGINE_DIR = Path(__file__).resolve().parent
ENGINE_DATA = ENGINE_DIR / "data"
STUDIO_HOME = Path(os.environ.get("STUDIO_HOME") or ENGINE_DIR.parent).resolve()
MODELS_DIR = STUDIO_HOME / "models"
USER_DATA = STUDIO_HOME / "data"
SYSTEMS_DIR = USER_DATA / "systems"


def key_file() -> Path:
    """The Gemini key file: gemini.key in the folder of the key files (keysdir.keys_dir())."""
    from keysdir import keys_dir
    return keys_dir() / "gemini.key"


# The key of the person whose call this is. The server sets it for one call (header, or the key the person saved).
PERSON_KEY = contextvars.ContextVar("PERSON_KEY", default=None)


def gemini_key():
    """The key of the Gemini API: the key of this person's call first, then the environment, then the key file.
    Returns None when there is none. The key is never printed, logged or returned to a caller outside the engine."""
    own = PERSON_KEY.get()
    if own:
        return own
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key
    try:
        return key_file().read_text().strip() or None
    except OSError:
        return None
