import re
import sys
import types
from pathlib import Path

import pytest

STUDIO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDIO))
from engine.atlas.atomic import ATOMS  # noqa: E402
from engine.tagged import Element, Ink, Screen  # noqa: E402

RULES_DIR = STUDIO.parent / "rules"


def ink(size=14, weight=400, colour="#222222", **kw):
    return Ink(size=size, weight=weight, colour=colour, contrast=kw.pop("contrast", 8.0), **kw)


def el(id, kind, box=(0, 0, 10, 10), text="", ink_=None, **kw):
    kw.setdefault("parent", id.rsplit(".", 1)[0] if "." in id else "")
    kw.setdefault("level", "atom" if kind in ATOMS else "organism")
    return Element(id=id, kind=kind, name=kw.pop("name", kind.title()), box=tuple(box), text=text, ink=ink_, **kw)


def scr(*els, w=1440, h=900, **kw):
    return Screen(width=w, height=h, elements=list(els), **kw)


"""Questions and calculations of data and money legibility: every rule has an entry, and each fact returns the right figures on a hand-made screen with the fault and on one without it."""
from engine.rules import data_money as MOD  # noqa: E402

SUBJECTS = ["data-and-money-legibility"]
NO_FACT_CASE = set()


def column(n, texts, x1=300, weight=400, colour="#222222", kind="value", table="table-1", col=1, x0=None):
    """n value atoms of one column; widths follow the text so that left and right edges differ."""
    out = []
    for i in range(n):
        t = texts[i % len(texts)] if isinstance(texts, list) else texts
        w = 8 * len(t)
        out.append(el("%s.line-%d.value-%d" % (table, i + 1, col), kind, (x1 - w if x0 is None else x0, 20 * i, x1 if x0 is None else x0 + w, 20 * i + 16), t, ink(14, weight, colour)))
    return out


def tbl(*kids, kind="table", id="table-1"):
    return scr(el(id, kind, (0, 0, 400, 800)), *kids)


# ---- DATA-1
bad1 = tbl(*column(24, "1,000"))
good1 = tbl(*column(23, "1,000"), el("table-1.line-24.value-1", "value", (200, 460, 300, 476), "9,999", ink(14, 600)))
bad1f = tbl(el("table-1.line-1.cell-1", "cell", fill="#ffcc00"), el("table-1.line-1.cell-2", "cell", fill="#00ccff"), el("table-1.line-1.cell-3", "cell", fill="#ff00cc"))
good1f = tbl(el("table-1.line-1.cell-1", "badge"), el("table-1.line-1.cell-2", "badge"))
# ---- DATA-2
def region(sizes, kids=()):
    return scr(el("stat-row-1", "stat-row", (0, 0, 800, 100)), *[el("stat-row-1.stat-%d.value-1" % (i + 1), "value", (i * 100, 0, i * 100 + 80, 40), "12", ink(s, 600)) for i, s in enumerate(sizes)], *kids)
bad2 = region([16, 16, 16])
good2 = region([32, 16, 16])
lv = lambda wt: [el("p.l%d" % i, "body", (0, 20 * i, 100, 20 * i + 16), "Cost: %d" % i, ink(14, wt)) for i in range(3)]
bad2b = scr(*lv(400))
good2b = scr(*lv(400)[:2])
def tiles(extra):
    out = [el("stat-row-1", "stat-row", (0, 0, 900, 100))]
    for i in range(1, 4):
        out += [el("stat-%d" % i, "stat", (i * 100, 0, i * 100 + 90, 80), level="molecule"), el("stat-%d.value-1" % i, "value", (0, 0, 10, 10), "12", ink(32)), el("stat-%d.label-1" % i, "label", (0, 0, 10, 10), "Orders", ink(10))]
        if extra:
            out.append(el("stat-%d.delta-1" % i, "delta", (0, 0, 10, 10), "+4%", ink(12)))
    return scr(*out)
# ---- DATA-3
def sp(h): return scr(*[el("stat-%d.plot-spark-1" % i, "plot-spark", (0, 0, 80, h)) for i in range(1, 4)])
long_cmp = scr(el("stat-1", "stat", level="molecule"), el("stat-1.value-1", "value", text="$482K"), el("stat-1.compare-1", "compare", text="▲ 12% vs same period last month"))
short_cmp = scr(el("stat-1", "stat", level="molecule"), el("stat-1.value-1", "value", text="$482K"), el("stat-1.compare-1", "compare", text="▲ 12% vs last month"))
# ---- DATA-4
chart_leg = scr(el("chart-1", "chart", (0, 0, 400, 300)), el("chart-1.legend-1", "legend", (300, 0, 400, 40), "Sales Cost"))
chart_lab = scr(el("chart-1", "chart", (0, 0, 400, 300)), el("chart-1.label-1", "label", (300, 0, 400, 20), "Sales"))
ring_bare = scr(el("card-1", "card", (0, 0, 200, 200)), el("card-1.plot-ring-1", "plot-ring", (0, 0, 100, 100)))
ring_num = scr(el("card-1", "card", (0, 0, 200, 200)), el("card-1.plot-ring-1", "plot-ring", (0, 0, 100, 100)), el("card-1.value-1", "value", (0, 0, 10, 10), "72%"))
# ---- DATA-5
def sorted_table(vals, mark):
    kids = [el("table-1.line-%d.value-1" % (i + 1), "value", (200, 20 * i, 300, 20 * i + 16), str(v), ink()) for i, v in enumerate(vals)]
    kids += [el("table-1.line-%d" % (i + 1), "list-item", (0, 20 * i, 400, 20 * i + 16)) for i in range(len(vals))]
    kids.append(el("table-1.head-1", "column-head", (200, 0, 300, 16), "Amount"))
    if mark: kids.append(el("table-1.head-1.chevron-1", "chevron", (290, 0, 300, 16)))
    return tbl(*kids)
bad5 = sorted_table([5, 90, 12, 7, 66, 1, 40, 23, 8, 77, 3, 51], False)
good5 = sorted_table(list(range(120, 0, -10)), True)
# ---- DATA-6
def labelled(n): return scr(el("chart-1", "chart", (0, 0, 400, 300)), *[el("chart-1.plot-dots-%d" % i, "plot-dots", (i * 10, 0, i * 10 + 8, 8)) for i in range(12)], *[el("chart-1.value-%d" % i, "value", (i * 10, 0, i * 10 + 8, 8), str(i + 10)) for i in range(n)])
# ---- DATA-7
def tally(parts, total, total_size, total_y):
    out = [el("tally-1", "card", (0, 0, 300, 200))]
    for i, p in enumerate(parts): out.append(el("tally-1.value-%d" % (i + 1), "value", (0, 30 * i, 100, 30 * i + 20), p, ink(14)))
    out.append(el("tally-1.total-1", "total", (0, total_y, 100, total_y + 30), total, ink(total_size, 700)))
    return scr(*out)
bad7 = tally(["2,000", "500"], "1,580", 14, 100)
good7 = tally(["2,000", "−500"], "1,500", 28, 100)
bad7o = tally(["2,000", "−500"], "1,500", 28, -40)
scattered = scr(*[el("stat-%d.price-1" % i, "price", (i * 300, 0, i * 300 + 80, 20), "€%d" % (i * 100), ink(14)) for i in range(1, 4)])
grouped = scr(*[el("tally-1.line-%d.price-1" % i, "price", (0, 30 * i, 80, 30 * i + 20), "€%d" % (i * 100), ink(14)) for i in range(1, 4)])
# ---- DATA-8
left_col = tbl(*column(5, ["1", "20", "300", "4,000", "55"], x0=100))
right_col = tbl(*column(5, ["1", "20", "300", "4,000", "55"], x1=300))
mixed_dec = tbl(*column(4, ["1.50", "2", "3.25", "4"]))
same_dec = tbl(*column(4, ["1.50", "2.00", "3.25", "4.00"]))
art_bad = scr(el("card-1.value-1", "value", text="NaN"), el("card-1.value-2", "value", text="1 members"))
art_good = scr(el("card-1.value-1", "value", text="12"), el("card-1.value-2", "value", text="1 member"), el("card-1.value-3", "value", text="-0.5%"))
# ---- DATA-9
dots_bad = scr(*[el("list-1.line-%d.dot-1" % i, "dot", (0, 0, 8, 8), fill=c) for i, c in enumerate(["#cc0000", "#00aa00"])])
dots_good = scr(*[x for i, c in enumerate(["#cc0000", "#00aa00"]) for x in (el("list-1.line-%d.dot-1" % i, "dot", (0, 0, 8, 8), fill=c), el("list-1.line-%d.label-1" % i, "label", text="Late"))])
grey_bad = scr(el("a.dot-1", "dot", fill="#d03030"), el("b.dot-1", "dot", fill="#186818"), el("a.label-1", "label", text="x"), el("b.label-1", "label", text="y"))
grey_good = scr(el("a.dot-1", "dot", fill="#202020"), el("b.dot-1", "dot", fill="#d0d0d0"), el("a.label-1", "label", text="x"), el("b.label-1", "label", text="y"))
# ---- DATA-10
def grid(w2, top2):
    mk = lambda i, w, top: [el("chart-%d" % i, "chart", (0, 0, w, 100), like="grid.chart"), el("chart-%d.axis-y-1" % i, "axis-y", text="0 %d" % top)]
    return scr(*mk(1, 100, 50), *mk(2, w2, top2))
# ---- DATA-11
def ring(n): return scr(el("plot-ring-1", "plot-ring", (0, 0, 100, 100)), *[el("plot-ring-1.slice-%d" % i, "dot") for i in range(n)])
def bars(yticks, fill="#999999", n=1):
    return scr(el("chart-1", "chart", (0, 0, 400, 300)), el("chart-1.axis-y-1", "axis-y", text=yticks), el("chart-1.axis-x-1", "axis-x", text="Jan Feb Mar Apr May"),
               *[el("chart-1.plot-bars-%d" % i, "plot-bars", fill=["#cc2222", "#2222cc", "#22aa22"][i % 3] if fill == "rainbow" else fill) for i in range(3)])
# ---- DATA-12
filler_bad = scr(el("list-1.line-1.name-1", "name", text="Item 1"), el("list-1.line-2.name-1", "name", text="Test user"))
filler_good = scr(el("list-1.line-1.name-1", "name", text="North Shop"), el("list-1.line-2.name-1", "name", text="Kim's Bakery"))
def rows(n, same):
    return scr(el("table-1", "table", (0, 0, 400, 800)), *[el("table-1.line-%d" % (i + 1), "list-item", (0, 20 * i, 400, 20 * i + 16)) for i in range(n)],
               *[el("table-1.line-%d.name-1" % (i + 1), "name", text="Acme" if same else "Client %d" % i) for i in range(n)])
# ---- DATA-13
def stats(n): return scr(*[el("stat-%d" % i, "stat", (0, 0, 10, 10), level="molecule") for i in range(n)])
two_ch = scr(el("chart-1", "chart", (0, 0, 400, 300)), el("chart-2", "chart", (0, 0, 380, 300)))
one_ch = scr(el("chart-1", "chart", (0, 0, 400, 300)), el("chart-2", "chart", (0, 0, 200, 100)))
fold_bad = scr(el("stat-1", "stat", (0, 1000, 100, 1100), level="molecule"), el("stat-2", "stat", (0, 0, 100, 100), level="molecule"), el("stat-3", "stat", (0, 0, 100, 100), level="molecule"), h=1400)
# ---- DATA-15
dial = scr(el("plot-gauge-1", "plot-gauge", (0, 0, 100, 100)))
bullet = scr(el("progress-bar-1", "progress-bar", (0, 0, 100, 20)))
def funnel(heights): return scr(el("plot-funnel-1", "plot-funnel", (0, 0, 300, 300)), *[el("plot-funnel-1.step-%d" % i, "plot-bars", (0, 0, 100, h)) for i, h in enumerate(heights)])
# ---- DATA-16 and 17
fc_bad = scr(el("chart-1", "chart", (0, 0, 400, 300)), el("chart-1.plot-line-1", "plot-line"))
fc_good = scr(el("chart-1", "chart", (0, 0, 400, 300)), el("chart-1.plot-line-1", "plot-line"), el("chart-1.label-1", "label", text="Forecast"))
map_bad = scr(el("map-1", "map", (0, 0, 400, 300)), el("map-1.legend-1", "legend", text="Orders"))
map_good = scr(el("map-1", "map", (0, 0, 400, 300)), el("map-1.legend-1", "legend", text="Late deliveries per 100 orders"), el("map-1.caption-1", "caption", text="Source: city office, 2026"))

f = lambda fn: (lambda facts: fn(facts))
CASES = [
    ("DATA-1", "one look in 24 values", bad1, good1, lambda fs: any(f_.now == 1 for f_ in says(fs, "values in one column"))),
    ("DATA-1", "filled cells", bad1f, good1f, lambda fs: bad_holds(fs, "cells with a fill")),
    ("DATA-2", "no leading figure", bad2, good2, lambda fs: bad_holds(fs, "Largest figure")),
    ("DATA-2", "label value lines", bad2b, good2b, lambda fs: bad_holds(fs, "Label: value")),
    ("DATA-2", "bare tiles", tiles(False), tiles(True), lambda fs: any(f_.now >= 3 for f_ in says(fs, "tiles hold a number"))),
    ("DATA-3", "figure alone", tiles(False), tiles(True), lambda fs: bad_holds(fs, "stand with nothing")),
    ("DATA-3", "sparkline height", sp(12), sp(30), lambda fs: bad_holds(fs, "sparklines")),
    ("DATA-3", "long comparison", long_cmp, short_cmp, lambda fs: bad_holds(fs, "comparison lines")),
    ("DATA-4", "legend key", chart_leg, chart_lab, lambda fs: bad_holds(fs, "keys that name")),
    ("DATA-4", "ring without number", ring_bare, ring_num, lambda fs: bad_holds(fs, "have no number")),
    ("DATA-4", "no basis word", scr(el("x", "value", text="€12")), scr(el("x", "value", text="€12"), el("y", "caption", text="Net of VAT, updated 2 min ago")), lambda fs: bad_holds(fs, "tell the basis")),
    ("DATA-5", "unsorted", bad5, good5, lambda fs: any(f_.now == "mixed" for f_ in says(fs, "runs"))),
    ("DATA-5", "no sort mark", bad5, good5, lambda fs: bad_holds(fs, "show a sort mark")),
    ("DATA-6", "values on every mark", labelled(12), labelled(0), lambda fs: any(f_.now >= 10 for f_ in says(fs, "values printed"))),
    ("DATA-7", "parts do not add", bad7, good7, lambda fs: bad_holds(fs, "Parts add to")),
    ("DATA-7", "total above parts", bad7o, good7, lambda fs: bad_holds(fs, "Total stands")),
    ("DATA-7", "scattered money", scattered, grouped, lambda fs: bad_holds(fs, "money figures")),
    ("DATA-8", "left aligned", left_col, right_col, lambda fs: bad_holds(fs, "right edges differ")),
    ("DATA-8", "mixed decimals", mixed_dec, same_dec, lambda fs: bad_holds(fs, "Decimals in one column")),
    ("DATA-8", "artefacts", art_bad, art_good, lambda fs: bad_holds(fs, "computing artefact")),
    ("DATA-9", "colour only dots", dots_bad, dots_good, lambda fs: bad_holds(fs, "colour alone")),
    ("DATA-9", "close greys", grey_bad, grey_good, lambda fs: any(f_.now < 0.1 for f_ in says(fs, "status colours differ"))),
    ("DATA-10", "panels differ", grid(160, 50), grid(100, 50), lambda fs: bad_holds(fs, "small charts")),
    ("DATA-10", "ranges differ", grid(100, 400), grid(100, 50), lambda fs: bad_holds(fs, "Highest tick")),
    ("DATA-11", "nine slices", ring(9), ring(3), lambda fs: bad_holds(fs, "ring or pie")),
    ("DATA-11", "axis ticks", bars("0 1k 2k"), bars("0 25 50 75 100"), lambda fs: bad_holds(fs, "Value axis")),
    ("DATA-11", "bars from 2,103", bars("2103 2200 2300 2400"), bars("0 25 50 75"), lambda fs: bad_holds(fs, "Bars: lowest tick")),
    ("DATA-11", "rainbow marks", bars("0 25 50 75", "rainbow"), bars("0 25 50 75"), lambda fs: any(f_.now >= 2 for f_ in says(fs, "Marks use"))),
    ("DATA-11", "shadow on marks", scr(el("chart-1", "chart", (0, 0, 9, 9)), el("chart-1.plot-bars-1", "plot-bars", shadow=True)), scr(el("chart-1", "chart", (0, 0, 9, 9)), el("chart-1.plot-bars-1", "plot-bars")), lambda fs: bad_holds(fs, "shadow or glow")),
    ("DATA-12", "filler", filler_bad, filler_good, lambda fs: bad_holds(fs, "read like filler")),
    ("DATA-12", "three equal rows", rows(3, True), rows(12, False), lambda fs: bad_holds(fs, "rows,")),
    ("DATA-12", "claim", scr(el("h", "title", text="Loved by 50,000 teams")), scr(el("h", "title", text="Plans")), lambda fs: bool(says(fs, "claims of count"))),
    ("DATA-12", "figure twice", scr(el("a.value-1", "value", text="1,204"), el("b.value-1", "value", text="1,204")), scr(el("a.value-1", "value", text="1,204"), el("b.value-1", "value", text="310")), lambda fs: bool(says(fs, "show twice"))),
    ("DATA-13", "eight figures", stats(8), stats(4), lambda fs: bad_holds(fs, "headline figures")),
    ("DATA-13", "equal charts", two_ch, one_ch, lambda fs: bad_holds(fs, "Second largest")),
    ("DATA-13", "below the fold", fold_bad, stats(3), lambda fs: bad_holds(fs, "reach below")),
    ("DATA-15", "dial for a target", dial, bullet, lambda fs: bad_holds(fs, "dials or rings")),
    ("DATA-15", "unequal funnel", funnel([40, 30, 20]), funnel([30, 30, 30]), lambda fs: bad_holds(fs, "bar heights differ")),
    ("DATA-16", "no forecast words", fc_bad, fc_good, lambda fs: any(f_.now == 0 for f_ in says(fs, "marks,"))),
    ("DATA-17", "count map", map_bad, map_good, lambda fs: bad_holds(fs, "map keys")),
    ("DATA-17", "no source", map_bad, map_good, lambda fs: bad_holds(fs, "name the source")),
]
def rule_ids():
    out = []
    for subject in SUBJECTS:
        out += re.findall(r"^### ([A-Z0-9]+-\d+)\b", (RULES_DIR / (subject + ".md")).read_text(encoding="utf-8"), re.M)
    return out


def test_entries_are_exactly_the_rules_of_the_subjects():
    ids = rule_ids()
    assert len(ids) == len(set(ids)) and ids
    assert sorted(MOD.RULES) == sorted(ids)


@pytest.mark.parametrize("rule", sorted(MOD.RULES))
def test_entry_shape(rule):
    e = MOD.RULES[rule]
    base = {"seen", "about", "ask", "facts", "fix", "kept"}
    assert base | ({"say"} if e["seen"] == "still" else set()) <= set(e) <= base | {"say"}
    assert len(e.get("say", "x")) <= 110
    assert len(e["fix"]) <= 70 and len(e["kept"]) <= 60 and e["fix"] and e["kept"]
    text = [e["fix"], e["kept"]] + [x for q in e["ask"] for x in (q["q"], q["yes"], q["no"])]
    for t in text:
        assert not re.search(r"\b[A-Z]{2,6}-\d+\b", t), t
        assert "\u2014" not in t and "\u2013" not in t, t
    if e["seen"] == "still":
        assert e["ask"] and callable(e["facts"])
        assert 0 < len(e["say"]) <= 110
        for q in e["ask"]:
            lim_ = {"name": 42, "now": 110, "now0": 110, "do": 120, "done": 60, "why": 90}
            for f, n in lim_.items():
                assert 0 < len(q[f]) <= n, (q["key"], f)
            assert "{" not in q["name"] and "{" not in q["now0"]
        assert len({q["key"] for q in e["ask"]}) == len(e["ask"])
        for q in e["ask"]:
            assert q["q"].endswith("?") and max(len(q["q"]), len(q["yes"]), len(q["no"])) <= 220
            assert q["yes"] != q["no"]
    else:
        assert 3 <= len(e["seen"].split()) <= 8 and "?" not in e["seen"]
        assert e["ask"] == [] and e["facts"] is None


@pytest.mark.parametrize("rule", sorted(r for r, e in MOD.RULES.items() if e["seen"] == "still"))
def test_empty_screen_gives_nothing_and_never_raises(rule):
    assert MOD.RULES[rule]["facts"](scr()) == []


def run(rule, screen):
    out = MOD.RULES[rule]["facts"](screen)
    names = {e.id for e in screen.elements}
    for f in out:
        assert len(f.says) <= 90 and len(f.at) <= 12 and f.holds in (True, False, None)
        assert set(f.at) <= names, f.at
        assert f.limit == "" or f.limit.strip()
    return out


@pytest.mark.parametrize("case", CASES, ids=[c[0] + ":" + c[1] for c in CASES])
def test_fact_on_fault_and_on_clean_screen(case):
    rule, name, bad, good, flag = case
    fb, fg = run(rule, bad), run(rule, good)
    assert fb, "no fact on the faulty screen"
    assert flag(fb), [(f.says, f.holds, f.now) for f in fb]
    assert not flag(fg), [(f.says, f.holds, f.now) for f in fg]


def test_every_rule_with_questions_has_a_fact_case():
    need = {r for r, e in MOD.RULES.items() if e["seen"] == "still" and e["facts"] is not None}
    assert need <= {c[0] for c in CASES} | NO_FACT_CASE


def test_limits_module_is_read_inside_the_function_not_at_import():
    src = Path(MOD.__file__).read_text(encoding="utf-8")
    assert not re.search(r"^(from \.\.limits|import .*limits)", src, re.M)


def test_every_value_the_file_asks_for_is_cited_by_its_rule():
    from engine.limits import limits
    src = Path(MOD.__file__).read_text(encoding="utf-8")
    asked = re.findall(r'lim\("([A-Z0-9]+-\d+)", "(\w+)"\)', src)
    missing = [(r, n) for r, n in asked if n not in limits(r)]
    assert not missing, missing


def bad_holds(facts, text):
    return any(text in f.says and f.holds is False for f in facts)


def says(facts, text):
    return [f for f in facts if text in f.says]


def test_every_fact_names_a_question_of_its_rule():
    for rule, name, bad, good, flag in CASES:
        keys = {q["key"] for q in MOD.RULES[rule]["ask"]}
        for f in run(rule, bad) + run(rule, good):
            assert getattr(f, "ask", "") in keys | {""}, (rule, f.says, getattr(f, "ask", ""))
