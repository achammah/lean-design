"""A person can act on it (DECIDE.md): the sure changes of the six truth screens are built again from
their saved verdicts and pictures (no model call), and each reads as one act on named parts."""
import json
import os
import re
from pathlib import Path

import pytest
from PIL import Image

from engine import consolidate, rebuild

# The saved readings of the six test screens: the folder LEAN_TRUTH names. Unset: those cases are left out.
TRUTH = Path(os.environ["LEAN_TRUTH"]) if os.environ.get("LEAN_TRUTH") else None
SAVED = [("analytics", "tool-model"), ("assets", "tool-model"), ("checkout", "tool-model"), ("console", "tool-model"),
         ("invoices", "tool-model"), ("schedule-phone", "tool-model")]
pytestmark = pytest.mark.skipif(not (TRUTH and (TRUTH / "tool-model").exists()),
                                reason="no saved readings: set LEAN_TRUTH to the folder of the saved readings")
DANGLING = re.compile(r"\b(for|of|the|a|an|to|its|or|and|until|with|in|on|than|at|by)\s*\.\s*($|[A-Z])")


def rebuild_from(result, picture):
    picture = picture.convert("RGB").resize(tuple(result["size"]))
    screen, _ = rebuild.screen_from_result(result, picture)
    decision = rebuild.decision_from_result(result, screen)
    for imp in result["improvements"] + result.get("possible", []):
        decision.places[imp["ask"]] = [(i, 1.0) for i in imp["at"]]
    improvements, _, _ = consolidate.build(picture.size, screen, decision, {})
    return screen, improvements, decision


def cases():
    out = []
    for name, folder in SAVED:
        if TRUTH is None:
            break
        f, png = TRUTH / folder / (name + ".json"), TRUTH / (name + ".png")
        if f.exists() and png.exists():
            out.append((name, json.loads(f.read_text()), Image.open(png)))
    return out


@pytest.fixture(scope="module")
def changes():
    out = []
    for name, result, picture in cases():
        screen, improvements, decision = rebuild_from(result, picture)
        out += [(name, screen, i) for i in improvements]
    return out


def test_there_are_changes_to_read(changes):
    assert len(changes) >= 10


def test_no_hidden_list_and_no_count_of_our_own_tagging(changes):
    for name, _, i in changes:
        text = " ".join([i["title"], i["now"], i["do"], i["done"]])
        assert not re.search(r"and \d+ more\b", text), (name, i["ask"], text)
        assert not re.search(r"\b(\w+) items of the \1\b|\b(\w+)s of the \2\b|\bin \d+ [\w ]+ of the [\w ]+\b", text), (name, i["ask"], text)


def test_no_text_ends_inside_a_sentence(changes):
    for name, _, i in changes:
        for field in ("title", "now", "do", "done", "why"):
            assert not DANGLING.search(i[field]), (name, i["ask"], field, i[field])
            assert "…" not in i[field]


def test_no_part_is_named_only_by_its_place(changes):
    for name, _, i in changes:
        for part in i["parts"]:
            assert part["kind"] and part["name"] == part["name"].strip(), (name, i["ask"], part)
            assert not re.search(r"\b(left|right|above|below|with) of?\b|\u201c", part["name"]), (name, i["ask"], part)
            assert part["name"] not in ("", "Part", "Text", "Empty"), (name, i["ask"], part)


def test_every_sure_change_has_every_part(changes):
    for name, screen, i in changes:
        assert i["parts"], (name, i["ask"])
        nameable = {x for p in consolidate.parts_of(screen, i["at"]) for x in p["ids"]}
        assert {x for p in i["parts"] for x in p["ids"]} <= nameable, (name, i["ask"])
        assert all(len(p["box"]) == 4 and len(p["boxes"]) == p["count"] == len(p["ids"]) for p in i["parts"])


def test_the_count_in_the_text_is_the_number_of_parts(changes):
    for name, _, i in changes:
        assert all(p["count"] == 1 and len(p["ids"]) == 1 for p in i["parts"]), (name, i["ask"])
        m = re.search(r"\b(?:these|In|in|on) (\d+) (?:texts|parts|buttons|icons|labels|headings|\w+s)\b", i["do"] + " " + i["now"])
        if m and i["ask"] not in ("AFFORD-10.one",):
            assert int(m.group(1)) == len(i["parts"]), (name, i["ask"], i["now"], i["do"], len(i["parts"]))


def test_no_garbled_or_cut_name(changes):
    for name, _, i in changes:
        for p in list(i["parts"]) + list(i["keep"]):
            n = p["name"]
            assert not re.search("[\u0100-\u024f\u0370-\uffff]", n.replace("\u2026", "").replace("\u2022", "").replace("\u203a", "").replace("\u20ac", "").replace("\u2013", "")), (name, i["ask"], n)
            assert n.count("(") == n.count(")") and not n.endswith("..."), (name, i["ask"], n)


NEIGHBOUR = re.compile(r"(right|left) of \u201c|(above|below) \u201c|with \u201c")


def test_no_sentence_names_a_part_by_its_neighbour_and_each_is_short(changes):
    for name, _, i in changes:
        for field in ("title", "now", "do", "done", "why"):
            assert not NEIGHBOUR.search(i[field]), (name, i["ask"], field, i[field])
        assert len(i["now"].split()) < 30, (name, i["ask"], i["now"])
        assert len(i["do"].split()) < 28, (name, i["ask"], i["do"])


def test_the_rest_says_where_it_is_when_it_shares_a_place(changes):
    for name, _, i in changes:
        assert not re.search(r"and \d+ other \w+ in in", i["now"]), (name, i["ask"])


def test_a_question_marked_not_sure_never_gives_a_sure_change(changes):
    from engine.rules import all_rules
    not_sure = {"%s.%s" % (r, a["key"]) for r, e in all_rules().items() for a in e.get("ask", []) if a.get("sure") is False}
    for name, _, i in changes:
        assert i["ask"] not in not_sure, (name, i["ask"])


def test_a_figure_is_never_on_the_wrong_side_of_its_limit(changes):
    for name, _, i in changes:
        text = i["now"] + " " + i["do"]
        assert not re.search(r"only (\d+(?:\.\d+)?) times the body\. A clear first text needs (\d+) times", text) or \
            float(re.search(r"only (\d+(?:\.\d+)?) times", text).group(1)) < float(re.search(r"needs (\d+) times", text).group(1)), (name, i["ask"], text)
        assert not i["ask"].startswith("HIER-1.") or i["figure"] is None or i["figure"]["now"] < max(x for x in i["figure"]["want"] if x is not None), (name, i["ask"])


def test_a_fact_of_another_question_is_not_the_measure_of_this_one(changes):
    for name, _, i in changes:
        if i["ask"] == "COPY-3.plain":
            assert "3 texts" not in i["do"] and "Three dots" not in i["now"], (name, i["do"])


def test_the_sentence_reads_as_one(changes):
    for name, _, i in changes:
        text = " ".join([i["now"], i["do"], i["done"]])
        assert not re.search(r"Only \u201c[^\u201d]+\u201d (carry|stay|stand|are|have)\b", text), (name, i["ask"], text)
        assert "; at most" not in text and not re.search(r"\b1 (other )?(buttons|texts|parts|icons)\b", text), (name, i["ask"], text)
        assert not re.search(r"\d+ [a-z ]+s the [a-z ]+ (left|right|above|below) of", text), (name, i["ask"], text)


def test_the_count_in_the_text_is_the_number_of_parts_it_lists(changes):
    for name, _, i in changes:
        if i["ask"] == "AFFORD-10.one":
            n = int(re.match(r"(\d+) buttons? (are|is) filled", i["now"]).group(1))
            listed = sum(p["count"] for p in i["parts"])
            assert n >= listed and n <= listed + 1, (name, n, listed, i["now"])
        assert not re.search(r"\b92 points\b", i["now"]), (name, i["now"])


def test_the_main_part_is_a_real_button_and_not_a_pager(changes):
    for name, screen, i in changes:
        if i["ask"] == "AFFORD-10.one":
            for word in [p["name"] for p in i["keep"] if p["name"]]:
                els = [e for e in screen.elements if e.text.strip() == word and e.kind.startswith("button")]
                assert els and not any(consolidate.pager(screen, e) for e in els), (name, word)


def test_other_icons_only_after_icons(changes):
    for name, _, i in changes:
        m = re.search(r"and \d+ other (icons?)\b", i["now"])
        if m:
            assert "text block" not in i["now"][:m.start()], (name, i["ask"], i["now"])


def test_every_sure_change_carries_its_parts_values_and_limit(changes):
    from schema import fact_problems
    for name, _, i in changes:
        assert fact_problems(i) == [], (name, i["ask"], fact_problems(i))


def test_two_parts_of_a_change_never_read_the_same(changes):
    for name, _, i in changes:
        names = [p["name"] for p in i["parts"]]
        assert len(names) == len(set(names)), (name, i["ask"], [n for n in names if names.count(n) > 1][:3])
        assert not any(p["name"] in ("Part", "Text") for p in i["parts"] + i["keep"]), (name, i["ask"])


def test_a_change_states_its_amount_and_the_figure_that_proves_it(changes):
    for name, _, i in changes:
        if i["ask"] == "HIER-8.budget":
            assert re.search(r"Change these \d+ texts to the style in their row", i["do"]) and re.search(r"At most \d+ percent", i["done"]), (name, i["do"], i["done"])
            assert all(e["target"]["kind"] == "style" for e in i["evidence"]) and len(i["evidence"]) == len(i["parts"])
        if i["ask"] == "DENS-3.crowd":
            assert "to the count in their row" in i["do"] and re.search(r"holds at most \d+ texts", i["done"]), (name, i["do"], i["done"])
            assert all(e["target"]["kind"] == "count" and e["holder"] for e in i["evidence"])
            assert "rare" not in i["do"] and "smallest texts first, then the palest" in i["do"]       # the instruction orders the texts: the smallest first, then the palest
        if i["ask"] == "COLOR-8.role":
            assert re.search(r"marks .+ on \d+ parts and .+ on \d+ other parts", i["now"]), (name, i["now"])
            assert "one job" in i["done"], (name, i["done"])


def test_the_now_of_a_row_says_filled_or_weight_and_colour(changes):
    for name, _, i in changes:
        if i["ask"] == "AFFORD-10.one":
            assert all(e["value"] == "filled" for e in i["evidence"]) and "because" in i["do"], (name, i["do"])
        if i["ask"] == "HIER-8.budget":
            assert all(re.fullmatch(r"weight \d+, colour #[0-9a-fA-F]{6}", e["value"]) for e in i["evidence"]), (name, i["evidence"][:1])
        if i["ask"] == "COPY-4.case":
            assert all(not re.search(r"^\W|\W$", e["value"]) for e in i["evidence"]), (name, [e["value"] for e in i["evidence"]])


def test_no_name_holds_an_engine_kind_such_as_text_block_or_list_item(changes):
    for name, _, i in changes:
        for row in list(i["parts"]) + list(i["keep"]) + list(i["evidence"]):
            assert not re.search(r"text block|list item", (row.get("name") or ""), re.I), (name, i["ask"], row["name"])
