"""The key of the person whose call it is must follow the work into every thread of one reading.

asyncio.to_thread copies the context. A ThreadPoolExecutor does not: its workers keep the context of the thread that made them,
so a pool inside a reading would fall back to the studio key. install() makes every submit carry the context of its caller.
"""
from __future__ import annotations

import concurrent.futures
import contextvars
import functools

_done = False
_local = contextvars.ContextVar("PERSON_KEY_LOCAL", default=None)


def install() -> None:
    global _done
    if _done:
        return
    original = concurrent.futures.ThreadPoolExecutor.submit

    @functools.wraps(original)
    def submit(self, fn, /, *args, **kwargs):
        ctx = contextvars.copy_context()
        return original(self, ctx.run, fn, *args, **kwargs)

    concurrent.futures.ThreadPoolExecutor.submit = submit
    _done = True


def person_key_var() -> contextvars.ContextVar:
    """engine.paths.PERSON_KEY when the engine is there, else a variable of our own (nothing reads it then)."""
    try:
        from engine import paths
        return paths.PERSON_KEY
    except Exception:
        return _local
