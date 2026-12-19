"""A per-request override of the limits of the rules: the server sets it before a reading of a signed-in person and clears it after.

    with use({"TYPE-5": {"typoTextFloor": 14}}):      # inside, `limit("TYPE-5", "typoTextFloor", ...)` of engine/rules/typography.py reads 14
        ...
    lookup(rule, name)             -> (low, high) / list of the override, or None when none is set (the studio's limit stands)
    as_limit(rule, name, figures)  -> the figures in the shape engine/limits.py gives that value (the relation stays the studio's), or None when
                                      the value does not exist or the count of figures does not fit its relation

A context variable: one request or thread never sees the override of another. Nothing is written anywhere."""
import contextlib
import contextvars
import math


_ACTIVE = contextvars.ContextVar("LIMIT_OVERRIDES", default=None)


def _studio_limits(rule):
    """engine/limits.py's answer, looked up at call time: the rule tests put a stand-in module in its place."""
    from .limits import limits
    return limits(rule)


def limit_info(rule):
    from . import limits as mod
    f = getattr(mod, "limit_info", None)
    return f(rule) if f else {}


def limits(rule):
    """The one lookup of every rule file: the studio's limits of the rule ({value id: limit}, as engine/limits.py gives them) with the figures of the person
    whose reading this is laid over them. Without an override it is engine/limits.py's answer, unchanged."""
    got = _ACTIVE.get()
    base = _studio_limits(rule)
    return {**base, **got[rule]} if got and got.get(rule) else base


def lookup(rule, name):
    got = _ACTIVE.get()
    return None if not got else (got.get(rule) or {}).get(name)


@contextlib.contextmanager
def use(values):
    """values: {rule id: {value id: figure | (low, high) | list}}; a bare figure takes the shape of the studio's relation."""
    shaped = {}
    for rule, names in (values or {}).items():
        for name, v in (names or {}).items():
            if not isinstance(v, (tuple, list)):
                v = as_limit(rule, name, [v])
            else:
                v = tuple(v)
            if v is not None:
                shaped.setdefault(rule, {})[name] = v
    token = _ACTIVE.set(shaped or None)
    try:
        yield
    finally:
        _ACTIVE.reset(token)


def as_limit(rule, name, figures):
    base = limit_info(rule).get(name)
    if base is None or not isinstance(figures, (list, tuple)) or not figures:
        return None
    try:
        n = [float(x) for x in figures]
    except (TypeError, ValueError):
        return None
    if not all(math.isfinite(x) and x >= 0 for x in n):
        return None
    rel = base["rel"]
    if rel == "atLeast" and len(n) == 1:
        return (n[0], None)
    if rel in ("atMost", "under") and len(n) == 1:
        return (None, n[0])
    if rel in ("exactly", "about") and len(n) == 1:
        return (n[0], n[0])
    if rel == "between" and len(n) == 2 and n[0] <= n[1]:
        return (n[0], n[1])
    if rel in ("oneOf", "never"):
        return tuple(n) if len(n) == len(base["n"]) or rel == "oneOf" else None
    return None
