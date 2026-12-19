"""engine/overrides.py: a per-request override of the limits that `limit(...)` of the rules reads."""
import threading

from engine import consolidate, decide, overrides
from engine.rules.typography import limit
from engine.tagged import Element, Ink, Screen


def test_no_override_reads_the_studios_limit():
    assert limit("TYPE-5", "typoTextFloor", 99, "lo") == 12.0
    assert overrides.lookup("TYPE-5", "typoTextFloor") is None


def test_an_override_moves_the_limit_inside_its_block_only_and_clears_after():
    with overrides.use({"TYPE-5": {"typoTextFloor": 14}}):
        assert limit("TYPE-5", "typoTextFloor", 99, "lo") == 14.0
        assert limit("TYPE-5", "typoProseMinSize", 99, "lo") == 16.0      # another value of the rule is the studio's
    assert limit("TYPE-5", "typoTextFloor", 99, "lo") == 12.0


def test_an_error_inside_the_block_still_clears_it():
    try:
        with overrides.use({"TYPE-5": {"typoTextFloor": 14}}):
            raise RuntimeError("x")
    except RuntimeError:
        pass
    assert limit("TYPE-5", "typoTextFloor", 99, "lo") == 12.0


def test_another_thread_does_not_see_the_override():
    seen = []
    with overrides.use({"TYPE-5": {"typoTextFloor": 14}}):
        t = threading.Thread(target=lambda: seen.append(limit("TYPE-5", "typoTextFloor", 99, "lo")))
        t.start()
        t.join()
    assert seen == [12.0]


def test_a_figure_keeps_the_shape_of_the_studios_relation():
    assert overrides.as_limit("TYPE-5", "typoTextFloor", [14]) == (14.0, None)       # at least
    assert overrides.as_limit("TYPE-5", "typoLeadingOverSize", [2, 3]) == (2.0, 3.0)  # between
    assert overrides.as_limit("A11Y-3", "a11yHeadingLevelStep", [2]) == (None, 2.0)   # at most
    assert overrides.as_limit("TYPE-5", "typoTextFloor", [14, 15]) is None            # the wrong count of figures
    assert overrides.as_limit("TYPE-5", "noSuchValue", [14]) is None


def ink(**k):
    return Ink(**{"size": 14, "colour": "#222222", "ground": "#ffffff", "contrast": 16, **k})


def one_text_screen(size):
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure, s.device = {}, "desktop"
    s.elements = [Element(id="page.body-0", kind="body", name="Text", level="atom", box=(10, 10, 400, 30), text="Some words here", ink=ink(size=size))]
    return s


def sure_changes(s):
    entries = decide.all_rules()
    v = {"TYPE-5": {"v": "kept", "p": 0.9, "yes": {}, "cut": {}, "real": {"size": 0.1}, "facts": decide.facts_text(entries["TYPE-5"], s)[1]}}
    improvements, _, _ = consolidate.build((1000, 600), s, decide.Decision(verdicts=v, places={}), {})
    return {i["ask"] for i in improvements}


def test_a_changed_limit_moves_the_verdict_of_a_fixture_across_the_limit():
    s = one_text_screen(12.5)                                   # 12.5 px: over the studio's floor of 12, more than 1 px (the tolerance) under 14
    assert "TYPE-5.size" not in sure_changes(s)
    with overrides.use({"TYPE-5": {"typoTextFloor": 14}}):
        assert "TYPE-5.size" in sure_changes(s)
    assert "TYPE-5.size" not in sure_changes(s)


# ---------------------------------------------------------------- every rule that reads a limit, not only the text rules
def _screen(elements):
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure, s.device, s.elements = {}, "desktop", elements
    return s


def test_colour_a_fourth_accent_hue_breaks_the_studios_limit_of_3_and_holds_under_a_person_limit_of_4():
    from engine.rules.colour import facts_color_3
    fills = ["#cc2222", "#22aa22", "#2222cc", "#cccc22"]
    s = _screen([Element(id="page.card-%d" % i, kind="card", name="Card", level="molecule", box=(10, 10 + 60 * i, 300, 60 + 60 * i), fill=c) for i, c in enumerate(fills)])
    assert facts_color_3(s)[0].holds is False and facts_color_3(s)[0].limit == "at most 3"
    with overrides.use({"COLOR-3": {"colorAccentMax": 4}}):
        assert facts_color_3(s)[0].holds is True and facts_color_3(s)[0].limit == "at most 4"
    assert facts_color_3(s)[0].holds is False


def test_layout_a_line_of_100_characters_breaks_the_studios_75_and_holds_under_a_person_limit_of_45_to_120():
    from engine.rules.layout_balance import facts_lay_4
    s = _screen([Element(id="page.body-0", kind="body", name="Text", level="atom", box=(10, 10, 900, 90), text="x" * 200, ink=ink(lines=2))])
    line = lambda: next(f for f in facts_lay_4(s) if f.says.startswith("Longest line"))
    assert line().holds is False and line().limit == "at most 75 characters"
    with overrides.use({"LAY-4": {"layLineLength": [45, 120]}}):
        assert line().holds is True and line().limit == "at most 120 characters"
    assert line().holds is False


def test_data_a_table_of_6_rows_is_skipped_at_the_studios_10_rows_and_read_under_a_person_limit_of_5():
    from engine.rules.data_money import facts_data_5
    els = [Element(id="page.table-1", kind="table", name="Table", level="organism", box=(0, 0, 400, 400))]
    for i in range(6):
        els.append(Element(id="page.table-1.line-%d" % i, kind="list-item", name="Row", level="molecule", box=(0, 40 * i, 400, 40 * i + 40)))
        els.append(Element(id="page.table-1.line-%d.value-1" % i, kind="value", name="Value", level="atom", box=(0, 40 * i, 100, 40 * i + 40), text=str(10 + i * 7), ink=ink()))
    s = _screen(els)
    assert facts_data_5(s) == []
    with overrides.use({"DATA-5": {"dataSortTableMinRows": 5}}):
        assert facts_data_5(s) != []
    assert facts_data_5(s) == []


def test_no_rule_file_reads_the_limits_of_the_studio_except_through_the_one_lookup():
    import pathlib
    import re
    root = pathlib.Path(__file__).resolve().parents[2] / "engine" / "rules"
    bad = []
    for f in sorted(root.glob("*.py")):
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"limits import|import limits|limit_info|\.limits\b|limits\.json", line) and "overrides" not in line:
                bad.append("%s:%d: %s" % (f.name, n, line.strip()))
    assert bad == []
