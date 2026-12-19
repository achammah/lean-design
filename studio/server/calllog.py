"""The calls of agents and programs, kept in memory only: no key, no picture, no text of a picture."""
from __future__ import annotations

import contextvars
import threading
import time
from collections import deque
from datetime import datetime

_lock = threading.Lock()
_rows: deque = deque(maxlen=500)
_n = 0
holder: contextvars.ContextVar = contextvars.ContextVar("lean_call_holder", default=None)


def record(who: str, call: str, what: str = "", ms: int = 0) -> None:
    global _n
    with _lock:
        _n += 1
        _rows.append({"n": _n, "at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "who": who, "call": call, "what": str(what or "")[:80], "ms": int(ms)})


def since(after: int = 0, limit: int = 50) -> list[dict]:
    with _lock:
        return [r for r in _rows if r["n"] > after][-limit:]


def latest() -> int:
    return _n


def note(what: str) -> None:
    """A handler says which thing the call was about (an assessment id, a rule id)."""
    h = holder.get()
    if h is not None:
        h["what"] = str(what)


def timed_mcp(name: str):
    """Decorator for an MCP tool: log its call, its subject and its time."""
    import functools

    def deco(fn):
        @functools.wraps(fn)
        async def wrapper(*a, **k):
            t0 = time.time()
            tok = holder.set({})
            try:
                return await fn(*a, **k)
            finally:
                what = (holder.get() or {}).get("what", "") or next((str(v) for kk, v in k.items() if kk in ("assessment_id", "rule_id", "system")), "")
                holder.reset(tok)
                record("mcp", name, what, (time.time() - t0) * 1000)
        return wrapper
    return deco
