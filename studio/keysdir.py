"""The one rule for the folder of the key files: $LEAN_KEYS_DIR, else ~/.lean-design.
gemini.key and stripe-test.key are read from that folder. Read at call time, so a test or a run can change it."""
import os
from pathlib import Path


def keys_dir() -> Path:
    env = os.environ.get("LEAN_KEYS_DIR", "").strip()
    return Path(env).expanduser() if env else Path.home() / ".lean-design"
