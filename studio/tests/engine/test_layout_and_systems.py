import json

import pytest

from engine import draw, layout, names, paths, systems
from engine.atlas import parts as grammar


def test_draw_a_line_of_pieces():
    svg = draw("r(icon, c(title!, body), spacer, button)", width=320)
    assert svg.startswith("<svg") and "</svg>" in svg


def test_draw_accepts_the_star_without_a_number():
    assert draw("c(r(logo, name, spacer, icon-button*), r(icon, label!)*, label)").startswith("<svg")


def test_draw_says_what_is_wrong():
    with pytest.raises(ValueError, match="unknown piece"):
        draw("r(icon, nonsense)")
    with pytest.raises(ValueError):
        draw("")


def item(kind, box, text=""):
    return {"a": kind, "b": box, "t": text}


def test_arrange_reads_rows_and_columns():
    atoms = [item("icon", [0, 0, 20, 20]), item("title", [30, 0, 120, 12], "Invoice"), item("body", [30, 14, 140, 24], "Paid"),
             item("button", [200, 0, 260, 24], "Open")]
    line = layout.arrange(atoms, [0, 0, 260, 24], layout.strongest(atoms))
    assert line == "r(icon, c(title!, body), spacer, button)"
    grammar.parse(line)


def test_arrange_folds_repeats():
    atoms = [item("icon", [0, 0, 10, 10]), item("icon", [20, 0, 30, 10]), item("icon", [40, 0, 50, 10])]
    assert layout.arrange(atoms, [0, 0, 50, 10], None) == "r(icon*3)"


def test_systems_read_types_and_join_the_naming_question(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "SYSTEMS_DIR", tmp_path)
    (tmp_path / "acme.json").write_text(json.dumps([
        {"id": "record-row", "system": "acme", "level": "molecule", "name": "Record row", "kind": "list-item",
         "line": "r(icon, c(title!, body), spacer, button)", "note": "one customer record", "extends": "list-item"},
        {"no": "id"}]))
    assert [t["id"] for t in systems.types("acme")] == ["record-row"]
    assert systems.types("lean") == [] and systems.types("../etc/passwd") == [] and systems.types("missing") == []
    question, extra = names.kind_question("acme")
    assert "t__record-row" in question["criteria"] and "none" in question["criteria"]
    kind, system_type, p = names.read_name({"probabilities": {"t__record-row": 0.8, "list-item": 0.1}}, extra)
    assert kind == "list-item" and system_type["id"] == "record-row" and p == 0.8


def test_a_frame_that_is_no_component_is_dropped():
    _, extra = names.kind_question("lean")
    assert names.read_name({"probabilities": {"none": 0.7, "card": 0.2}}, extra) is None
    assert names.read_name({"probabilities": {"card": 0.9}}, extra)[0] == "card"
    assert names.read_name(None, extra) is None


def test_builtin_types_carry_svg_and_count():
    import engine
    everything = engine.types()
    assert len(everything) > 1700 and all(t["svg"].startswith("<svg") for t in everything)
    assert {"id", "system", "level", "name", "kind", "line", "svg", "count"} <= set(everything[0])
    assert all(t["level"] == "molecule" for t in engine.types("molecule"))
