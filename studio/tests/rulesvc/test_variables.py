"""The list a person types into when writing a rule: every variable of the library, with a plain name and its reference exactly as the Lean source writes it."""
import re

import rulesvc


def test_every_variable_has_a_name_a_sentence_and_its_own_reference():
    V = rulesvc.variables()
    assert len(V) == len(rulesvc.values()) and len({v["id"] for v in V}) == len(V)
    for v in V:
        assert v["name"] and v["says"] and not re.search(r"[a-z][A-Z]", v["name"]), v["id"]
        m = re.fullmatch(r"\{\{val (\w+) 0 \| ([^{}]*)\}\}", v["mark"])
        assert m and m.group(1) == v["id"], v["mark"]
        assert {int(k) for k in re.findall(r"⟨(\d+)⟩", m.group(2))} <= set(range(max(1, len(v["n"])))), v["mark"]


def test_a_decimal_keeps_its_point_and_a_range_its_two_ends():
    by = {v["id"]: v for v in rulesvc.variables()}
    assert "⟨0⟩.⟨1⟩" in by["craftBeautyEaseCorrelation"]["mark"] and by["craftBeautyEaseCorrelation"]["n"] == [0, 5]
    assert "⟨0⟩ to ⟨1⟩" in by["spaceBandSpacious"]["mark"]
    assert by["spaceAdjGap"]["mark"] == "{{val spaceAdjGap 0 | ≥⟨0⟩px}}" and "SPACE-6" in by["spaceAdjGap"]["rules"]
