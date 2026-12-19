"""The operator's addresses about the host and its speed: one file, one registration line in app.py. Every address answers 404 without the operator token
(the check of the other operator routes, public._operator_ok), as if it did not exist.

GET  /api/operator/host   the facts of the host: memory, shared memory, limits, processors, kernel, versions, and the speed settings of the engine when it has them.
POST /api/operator/speed  {"workers": n or null, "threads": n or null} -> engine.tall.override(workers=, threads=), when the engine has it.
GET  /api/operator/speed?workers=n&threads=n  the same, for a public site: the public mode lets no write through that is not in its list (server/public.py), a GET passes.
"""
from __future__ import annotations

import asyncio
import importlib
import logging
import os
from pathlib import Path

from fastapi import Request

from . import shots
from .errors import StudioError

_log = logging.getLogger("studio.shots")
NOT_HERE = "Nothing here. Check the address."
NO_SPEED = "The speed setting is not in this version."
ENV_NAMES = ("NOMAD_CPU_LIMIT", "NOMAD_CPU_CORES")  # the only two variables whose values are ever shown


def tall_module():
    try:
        return importlib.import_module("engine.tall")
    except Exception:  # noqa: BLE001  the engine may not be there, or not have the module
        return None


def tall_settings():
    """engine.tall.settings() when it exists and gives a dict, else None. Never raises: the call is guarded, so a broken setting never hurts a reading."""
    try:
        f = getattr(tall_module(), "settings", None)
        if not callable(f):
            return None
        got = f()
        return got if isinstance(got, dict) else None
    except Exception as e:  # noqa: BLE001
        return {"error": type(e).__name__}


def _text(path: str):
    try:
        return Path(path).read_text().strip()
    except Exception:  # noqa: BLE001  missing, or no UTF-8 text
        return None


def cpu_facts(root: str | None = None) -> dict:
    """What the container and the machine say about the processors: cpu.max (whole text), cpu.weight (or the v1 cpu.shares), the throttling counters of cpu.stat,
    the processors the server may run on, the processors the machine has, two named variables of the scheduler, the load averages."""
    root = root or shots.CGROUP_ROOT
    max_text = _text(f"{root}/cpu.max")
    weight = _text(f"{root}/cpu.weight")
    stat_text = _text(f"{root}/cpu.stat")
    if max_text is None:  # cgroup v1
        quota, period = _text(f"{root}/cpu/cpu.cfs_quota_us"), _text(f"{root}/cpu/cpu.cfs_period_us")
        max_text = f"{quota} {period}" if quota is not None and period is not None else None
        weight = _text(f"{root}/cpu/cpu.shares")
        stat_text = _text(f"{root}/cpu/cpu.stat")
    stat = {}
    for line in (stat_text or "").splitlines():
        k, _, v = line.partition(" ")
        if k in ("nr_periods", "nr_throttled", "throttled_usec", "throttled_time"):
            stat[k] = int(v) if v.strip().isascii() and v.strip().isdigit() else None
    try:
        affinity = len(os.sched_getaffinity(0))
    except (AttributeError, OSError):
        affinity = None
    try:
        load = [round(x, 2) for x in os.getloadavg()]
    except OSError:
        load = None
    return {"cpu_max": max_text, "cpu_weight": weight, "cpu_stat": stat or None, "affinity": affinity, "cpu_count": os.cpu_count(),
            "env": {k: os.environ.get(k) for k in ENV_NAMES}, "load": load}


def host_facts() -> dict:
    """The facts of the host; a fact that cannot be read is null, the answer is always given."""
    out = shots._safe(shots.host_report, {})
    out["cpu"] = shots._safe(cpu_facts, None)
    out["tall"] = shots._safe(tall_settings, None)
    return out


def _allowed(request: Request) -> bool:
    from .public import _operator_ok
    return _operator_ok(request.headers)


def _number(v, name: str):
    """null, or a whole number from 1 to 64: an integer, or a string of ASCII digits (the query). Anything else (1.9, 1e400, a list, a bool) is an answer 400."""
    if v is None or v == "null" or v == "":
        return None
    if isinstance(v, bool) or isinstance(v, float) or not isinstance(v, (int, str)):
        raise StudioError(f"{name} must be a whole number from 1 to 64, or null.", 400)
    if isinstance(v, str):
        if not (v.isascii() and v.isdigit() and len(v) <= 3):
            raise StudioError(f"{name} must be a whole number from 1 to 64, or null.", 400)
        v = int(v)
    if not 1 <= v <= 64:
        raise StudioError(f"{name} must be a whole number from 1 to 64, or null.", 400)
    return v


def set_speed(workers, threads) -> dict:
    """Call engine.tall.override(workers=, threads=); one line in the log with the numbers. When the engine function raises, one line "speed change failed: <name>"
    and an error: nothing claims a change."""
    f = getattr(tall_module(), "override", None)
    if not callable(f):
        raise StudioError(NO_SPEED, 404)
    w, t = _number(workers, "workers"), _number(threads, "threads")
    try:
        got = f(workers=w, threads=t)
    except Exception as e:  # noqa: BLE001
        _log.warning("speed change failed: %s", type(e).__name__)
        raise StudioError(f"The speed was not changed: the engine refused it ({type(e).__name__}).", 500) from None
    _log.warning("speed set by the operator: workers=%s threads=%s -> %s", w, t, got)
    return {"workers": w, "threads": t, "result": got}


def register(app) -> None:
    @app.get("/api/operator/host")
    async def operator_host(request: Request):
        if not _allowed(request):
            raise StudioError(NOT_HERE, 404)
        return await asyncio.to_thread(host_facts)

    @app.post("/api/operator/speed")
    async def operator_speed_post(request: Request):
        if not _allowed(request):
            raise StudioError(NOT_HERE, 404)
        try:
            b = await request.json()
        except ValueError:
            raise StudioError("Send a JSON body like {\"workers\": 3, \"threads\": null}.", 400) from None
        if not isinstance(b, dict):
            raise StudioError("Send a JSON body like {\"workers\": 3, \"threads\": null}.", 400)
        return await asyncio.to_thread(set_speed, b.get("workers"), b.get("threads"))

    @app.get("/api/operator/speed")
    async def operator_speed_get(request: Request):
        if not _allowed(request):
            raise StudioError(NOT_HERE, 404)
        q = request.query_params
        return await asyncio.to_thread(set_speed, q.get("workers"), q.get("threads"))
