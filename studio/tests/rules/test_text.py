"""The text of every change (DECIDE.md, "The text of a change") for the 8 subjects of the typography group."""
import inspect
import re

import pytest

from engine.rules import copy_words, depth, grouping, hierarchy, locale_rules, spacing, tables, typography

MODULES = [typography, hierarchy, copy_words, locale_rules, spacing, grouping, tables, depth]
BANNED = ("hierarchy", "affordance", "emphasis", "quiet", "treatment", "pattern", "semantic", "scale", "grid", "token", "primary",
          "secondary", "surface", "density", "rhythm", "should", "ensure", "consider")
SLOTS = {"n", "at", "now", "want", "main"}
LIMITS = {"say": 110, "name": 42, "now": 110, "now0": 110, "do": 120, "done": 60, "why": 90}
ENTRIES = [(rid, e) for m in MODULES for rid, e in m.RULES.items() if e["seen"] == "still"]
ASKS = [(rid, a) for rid, e in ENTRIES for a in e["ask"]]


def slots(text):
    return set(re.findall(r"\{(\w+)\}", text))


def plain(text):
    return re.sub(r"\{\w+\}", "x", text)


def sentences(text):
    return [x for x in re.split(r"(?<=[.!?])\s+", plain(text).strip()) if x]


def test_counts():
    assert len(ENTRIES) == 60 and len(ASKS) >= 100


@pytest.mark.parametrize("rid,entry", ENTRIES, ids=[r for r, _ in ENTRIES])
def test_the_rule_has_its_plain_sentence(rid, entry):
    say = entry["say"]
    assert 0 < len(say) <= LIMITS["say"] and not slots(say) and len(sentences(say)) == 1
    assert len(say.split()) <= 16 and say.endswith(".")


@pytest.mark.parametrize("rid,ask", ASKS, ids=["%s.%s" % (r, a["key"]) for r, a in ASKS])
def test_every_part_of_the_text_exists_and_is_short_and_plain(rid, ask):
    for part, most in LIMITS.items():
        if part == "say":
            continue
        assert isinstance(ask.get(part), str) and 0 < len(ask[part]) <= most, (rid, ask["key"], part, len(ask.get(part, "")))
    assert isinstance(ask["from"], tuple)
    for part in ("name", "now0", "why"):
        assert not slots(ask[part]), (rid, ask["key"], part)               # no slot where there is no measure
    for part in ("now", "do", "done"):
        assert slots(ask[part]) <= SLOTS, (rid, ask["key"], part)
        if not ask["from"]:
            assert not (slots(ask[part]) & {"now", "want"}), (rid, ask["key"], part)   # nothing measured fills them
    for part in ("name", "now", "now0", "do", "done", "why", "q", "yes", "no"):
        for sentence in sentences(ask[part]):
            assert len(sentence.split()) <= 16, (rid, ask["key"], part, sentence)
        low = plain(ask[part]).lower()
        for word in BANNED:
            assert not re.search(r"\b%s\b" % word, low), (rid, ask["key"], part, word)
        assert "—" not in ask[part] and "–" not in ask[part]
    assert not re.search(r"\b(?:list )?item \d|\b[a-z]+-\d\b", plain(ask["now"]).lower()), "no number from our own naming"


@pytest.mark.parametrize("rid,entry", ENTRIES, ids=[r for r, _ in ENTRIES])
def test_the_short_names_follow_the_same_plain_words(rid, entry):
    for part in ("say", "fix", "kept"):
        assert slots(entry[part]) <= SLOTS
        low = plain(entry[part]).lower()
        for word in BANNED:
            assert not re.search(r"\b%s\b" % word, low), (rid, part, word)


@pytest.mark.parametrize("rid,ask", ASKS, ids=["%s.%s" % (r, a["key"]) for r, a in ASKS])
def test_the_facts_that_fill_the_slots_exist(rid, ask):
    module = next(m for m in MODULES if rid in m.RULES)
    source = inspect.getsource(module)
    for prefix in ask["from"]:
        assert '"%s' % prefix in source, (rid, prefix)
    if slots(ask["now"]) & {"now", "want"}:
        assert module.RULES[rid]["facts"] is not None


def test_every_still_rule_has_a_question_and_a_fact_or_says_none():
    for rid, e in ENTRIES:
        assert e["ask"]
        for a in e["ask"]:
            if a["from"]:
                assert e["facts"] is not None, rid
