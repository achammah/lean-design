"""On the tagged pictures: no box cuts a word, no two boxes cross, no two boxes of one kind are twins."""
import json
from pathlib import Path

import pytest

from engine import tree
from engine.tagged import Screen

TAGGED = Path(__file__).resolve().parents[2] / "data" / "tagged"
FILES = sorted(f for f in TAGGED.glob("*.json") if not f.name.endswith(".meta.json"))
pytestmark = pytest.mark.skipif(not FILES, reason="no tagged pictures in studio/data/tagged")


def frames_and_texts(path):
    s = Screen.from_dict(json.loads(path.read_text()))
    boxed = ("tag", "button", "button-primary", "select", "hint", "tab", "key", "link")      # their box is the control, not the words
    return [e for e in s.elements if e.level != "atom"], [e for e in s.elements if e.level == "atom" and e.text and e.kind not in boxed]


@pytest.mark.parametrize("path", FILES, ids=[f.stem for f in FILES])
def test_no_box_cuts_a_word(path):
    frames, texts = frames_and_texts(path)
    cut = [(f.id, t.id) for f in frames for t in texts if tree.OUT < tree.common(f.box, t.box) / max(tree.area(t.box), 1e-9) < tree.IN]
    assert cut == [], cut[:5]


@pytest.mark.parametrize("path", FILES, ids=[f.stem for f in FILES])
def test_no_two_boxes_cross(path):
    frames, _ = frames_and_texts(path)
    boxes = [{"box": f.box, "holds": frozenset()} for f in frames]
    crossing = [(frames[i].id, frames[j].id) for i in range(len(frames)) for j in range(i + 1, len(frames)) if tree.crosses(boxes[i], boxes[j])]
    assert crossing == [], crossing[:5]


@pytest.mark.parametrize("path", FILES, ids=[f.stem for f in FILES])
def test_no_twins(path):
    frames, _ = frames_and_texts(path)
    twins = [(a.id, b.id) for i, a in enumerate(frames) for b in frames[i + 1:]
             if a.kind == b.kind and a.kind not in tree.HOLDS_OWN_KIND and tree.common(a.box, b.box) > 0.86 * min(tree.area(a.box), tree.area(b.box))]
    assert twins == [], twins[:5]
