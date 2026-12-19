"""Settings read once from the environment. No key ever leaves this module's callers."""
from __future__ import annotations

import os
from pathlib import Path

STUDIO_DIR = Path(__file__).resolve().parent.parent


def home() -> Path:
    return Path(os.environ.get("STUDIO_HOME") or STUDIO_DIR).resolve()


def data_dir() -> Path:
    return home() / "data"


def token() -> str | None:
    t = os.environ.get("LEAN_TOKEN", "").strip()
    return t or None


def local_mode() -> bool:
    """Local mode = no token. Only then may a caller name a file path."""
    return token() is None


def extra_hosts() -> set[str]:
    raw = os.environ.get("LEAN_ALLOWED_HOSTS", "")
    return {h.strip().lower() for h in raw.split(",") if h.strip()}


MAX_BYTES = 25 * 1024 * 1024
MAX_PIXELS = 100_000_000  # a screenshot of 100 megapixels is already absurd
MAX_WIDTH = 2000
SMALL_WIDTH = 720
MAX_QUEUE = 2  # readings at once
PICTURE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff"}


def gemini_key_present() -> bool:
    if os.environ.get("GEMINI_API_KEY", "").strip():
        return True
    from keysdir import keys_dir
    return (keys_dir() / "gemini.key").is_file()


def app_dir() -> Path:
    """The folder `app/` of the repository: scenes and the atlas. $LEAN_APP_DIR, else app/ beside or above studio/."""
    env = os.environ.get("LEAN_APP_DIR")
    for c in ([Path(env)] if env else []) + [STUDIO_DIR.parent / "app", STUDIO_DIR / "app"]:
        if c.is_dir():
            return c
    return STUDIO_DIR.parent / "app"


def scenes_dir() -> Path:
    return app_dir() / "scenes"
