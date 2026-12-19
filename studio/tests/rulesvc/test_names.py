"""The plain names of the variables: every file in rulesvc/names."""
import json
import re
from pathlib import Path

import pytest

from engine.paths import ENGINE_DATA

# rules.json holds the plain sentence of rules (keyed by rule id) and quantities.json the part and measure of each quantity: neither is a list of variables
FILES = sorted(p for p in (Path(__file__).resolve().parents[2] / "rulesvc" / "names").glob("*.json") if p.name not in ("rules.json", "quantities.json"))
BANNED = ("hierarchy", "affordance", "emphasis", "quiet", "treatment", "pattern", "semantic", "scale", "grid", "token", "primary",
          "secondary", "surface", "density", "rhythm", "should", "ensure", "consider")
UNITS = r"\b(px|pt|em|ch|deg|percent|pixels?|ms|rem)\b"


def ids():
    data = json.load(open(ENGINE_DATA / "limits.json", encoding="utf-8"))
    return {name for rule in data.values() for name in rule}


def entries():
    return [(f.name, k, v) for f in FILES for k, v in json.load(open(f, encoding="utf-8")).items()]


def test_there_are_files():
    assert FILES and len(entries()) >= 240


def test_every_id_exists():
    known = ids()
    assert [k for _, k, _ in entries() if k not in known] == []


def test_no_id_in_two_files_and_no_name_twice():
    keys = [k for _, k, _ in entries()]
    assert len(keys) == len(set(keys))
    names = [v["name"].lower() for _, _, v in entries()]
    assert len(names) == len(set(names)), sorted({n for n in names if names.count(n) > 1})


@pytest.mark.parametrize("file,key,value", entries(), ids=lambda x: str(x)[:40])
def test_each_name_is_plain_and_short(file, key, value):
    name, says = value["name"], value["says"]
    assert set(value) == {"name", "says"}
    assert 2 <= len(name.split()) <= 5 and len(name) <= 34, (key, name)
    assert 0 < len(says) <= 90 and len(re.split(r"(?<=[.!?])\s", says.strip())) == 1, (key, says)
    for text in (name, says):
        low = text.lower()
        assert not re.search(r"\d", text), (key, text)                       # no figure
        assert not re.search(UNITS, low) and "%" not in text and "°" not in text and ":" not in name, (key, text)
        assert not re.search(r"[a-z][A-Z]", text), (key, text)                # no code word such as copySalesWords
        for word in BANNED:
            assert not re.search(r"\b%s\b" % word, low), (key, word)
        assert "—" not in text and "–" not in text
