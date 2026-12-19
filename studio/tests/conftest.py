"""A test that is not a live test starts with an EMPTY folder of key files, whatever LEAN_KEYS_DIR holds outside.
A live test (its module name ends with _live) reads the outside value, which is kept as LEAN_KEYS_DIR_OUTSIDE.
The variable is emptied for the whole session at once, so a studio that a fixture of module or session scope starts (a subprocess too) inherits the empty folder."""
import atexit
import os
import shutil
import tempfile

import pytest

_OUTSIDE = os.environ.get("LEAN_KEYS_DIR_OUTSIDE") or os.environ.get("LEAN_KEYS_DIR", "")
os.environ["LEAN_KEYS_DIR_OUTSIDE"] = _OUTSIDE
_EMPTY = tempfile.mkdtemp(prefix="lean-empty-keys-")
atexit.register(shutil.rmtree, _EMPTY, True)
os.environ["LEAN_KEYS_DIR"] = _EMPTY


def _live(name: str) -> bool:
    return os.path.basename(str(name)).rsplit(".", 1)[0].endswith("_live")


def _outside(on: bool):
    if on and _OUTSIDE:
        os.environ["LEAN_KEYS_DIR"] = _OUTSIDE
    elif on:
        os.environ.pop("LEAN_KEYS_DIR", None)
    else:
        os.environ["LEAN_KEYS_DIR"] = _EMPTY


@pytest.hookimpl(hookwrapper=True)
def pytest_make_collect_report(collector):
    """A live module decides at import (skipif on the key) with the outside value."""
    live = _live(getattr(collector, "path", "") or collector.name) and collector.__class__.__name__ == "Module"
    if live:
        _outside(True)
    try:
        yield
    finally:
        if live:
            _outside(False)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(item, nextitem):
    """The whole run of one test (setup with every fixture of any scope, call, teardown) has the folder of its kind."""
    _outside(_live(item.module.__name__))
    try:
        yield
    finally:
        _outside(False)
