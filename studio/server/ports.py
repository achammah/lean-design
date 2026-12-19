"""The only place that knows if the engine and the rules service are real.

They are imported lazily. When one is missing (or LEAN_ENGINE=fake / LEAN_RULES=fake), server/fake.py answers with a
fixture of the exact contract shape. Callers get the same functions either way and read `is_demo(...)` only for /api/health.
"""
from __future__ import annotations

import importlib
import os
import sys
import threading

from . import config

_lock = threading.Lock()
_cache: dict[str, tuple[object, str | None]] = {}  # name -> (module, reason it is a stand-in)


def _load(name: str, needs: tuple[str, ...], force_env: str):
    with _lock:
        if name in _cache:
            return _cache[name]
        if str(config.STUDIO_DIR) not in sys.path:
            sys.path.insert(0, str(config.STUDIO_DIR))
        from . import fake
        stand_in = fake.engine if name == "engine" else fake.rules
        if os.environ.get(force_env, "").lower() == "fake":
            res = (stand_in, f"{force_env}=fake")
        else:
            try:
                mod = importlib.import_module(name)
                missing = [n for n in needs if not hasattr(mod, n)]
                res = (mod, None) if not missing else (stand_in, f"package '{name}' has no {', '.join(missing)} yet")
            except Exception as e:  # missing package or a missing dependency inside it
                res = (stand_in, f"package '{name}' not available: {type(e).__name__}: {str(e)[:120]}")
        _cache[name] = res
        return res


def reset() -> None:
    """For tests: forget what was loaded."""
    with _lock:
        _cache.clear()


def engine():
    return _load("engine", ("assess", "draw"), "LEAN_ENGINE")[0]


def rules():
    return _load("rulesvc", ("list_rules", "get_rule", "check"), "LEAN_RULES")[0]


def status() -> dict:
    return {"engine": "real" if _load("engine", ("assess", "draw"), "LEAN_ENGINE")[1] is None else "demo",
            "rules": "real" if _load("rulesvc", ("list_rules", "get_rule", "check"), "LEAN_RULES")[1] is None else "demo"}


def reasons() -> list[str]:
    out = []
    for n, needs, env in (("engine", ("assess", "draw"), "LEAN_ENGINE"), ("rulesvc", ("list_rules", "get_rule", "check"), "LEAN_RULES")):
        r = _load(n, needs, env)[1]
        if r:
            out.append(r)
    return out


def examples():
    """The package `examples` (real examples of each rule), or the stand-in that answers zeros."""
    with _lock:
        if "examples" in _cache:
            return _cache["examples"][0]
    if str(config.STUDIO_DIR) not in sys.path:
        sys.path.insert(0, str(config.STUDIO_DIR))
    from . import fake
    try:
        mod = importlib.import_module("examples")
        res = (mod, None) if all(hasattr(mod, n) for n in ("for_rule", "counts")) else (fake.examples, "package 'examples' has no for_rule yet")
    except Exception as e:
        res = (fake.examples, f"package 'examples' not available: {type(e).__name__}")
    with _lock:
        _cache["examples"] = res
    return res[0]


def draft_fn():
    """rulesvc.draft when the rules service has it, else the demo one."""
    fn = getattr(rules(), "draft", None)
    if callable(fn):
        return fn
    from . import fake
    return fake.rules.draft
