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


"""Questions and calculations of navigation and orientation: every rule has an entry, and each fact returns the right figures on a hand-made screen with the fault and on one without it."""
from engine.rules import navigation as MOD  # noqa: E402

SUBJECTS = ["navigation-and-orientation"]
NO_FACT_CASE = set()


def menu(kind, labels, nid="side-nav-1", active=None, icons=False, x=0, **kw):
    out = [el(nid, kind, (x, 0, x + 200, 600), **kw)]
    for i, t in enumerate(labels):
        out.append(el("%s.item-%d" % (nid, i + 1), "link", (x, 40 * i, x + 200, 40 * i + 36), "" if icons else t, state="active" if i == active else "", ink_=ink(14, 400)))
        if icons:
            out.append(el("%s.item-%d.icon-1" % (nid, i + 1), "icon", (x, 40 * i, x + 20, 40 * i + 20)))
    return out


def with_page(*kids, **kw):
    return scr(*kids, **kw)


# ---- NAV-1
full = with_page(el("top-bar-1", "top-bar", (0, 0, 1440, 56)), el("top-bar-1.logo-1", "logo", (0, 0, 80, 56), "Atlas"), el("top-bar-1.search-1", "search", (900, 10, 1100, 40)),
                 el("title-1", "title", (300, 100, 600, 140), "Customers", ink(28, 700)), *menu("side-nav", ["Home", "Customers"], "side-nav-1", 1))
bare = with_page(el("button-1", "button", (0, 300, 80, 330), "Back"))
# ---- NAV-2
three = with_page(*menu("side-nav", ["A", "B"]), *menu("tabs", ["A", "B"], "tabs-1"), el("breadcrumb-1", "breadcrumb", (0, 0, 100, 20)))
one = with_page(*menu("tabs", ["A", "B"], "tabs-1"))
crumb_bad = with_page(el("breadcrumb-1", "breadcrumb", (0, 0, 300, 20)), el("breadcrumb-1.crumb-1", "crumb", text="Home"), el("breadcrumb-1.crumb-2", "crumb", text="Settings"), el("breadcrumb-1.crumb-3", "crumb", text="Email"))
crumb_good = with_page(el("breadcrumb-1", "breadcrumb", (0, 0, 300, 20)), el("breadcrumb-1.crumb-1", "crumb", text="Home"), el("breadcrumb-1.crumb-1.link-1", "link", text="Home"),
                       el("breadcrumb-1.crumb-2", "crumb", text="Settings"), el("breadcrumb-1.crumb-2.link-1", "link", text="Settings"), el("breadcrumb-1.crumb-3", "crumb", text="Email"))
# ---- NAV-3
many = with_page(*menu("side-nav", ["Home", "Sales", "Stock", "Orders", "Clients", "Reports", "Admin"]))
few = with_page(*menu("side-nav", ["Home", "Sales", "Stock"]))
mixed = with_page(*menu("side-nav", ["A"]), *menu("tabs", ["B"], "tabs-1"), *menu("bottom-nav", ["C"], "bottom-nav-1"))
icon_only = with_page(*menu("side-nav", ["A", "B"], icons=True))
long_labels = with_page(*menu("side-nav", ["Home page of the company", "Sales"]))
danger = with_page(*menu("side-nav", ["Home", "Delete workspace", "Reports"]))
# ---- NAV-4
def bar(n): return with_page(el("top-bar-1", "top-bar", (0, 0, 1440, 56)), *[el("top-bar-1.icon-button-%d" % i, "icon-button") for i in range(n)])
# ---- NAV-5
def tabs(act_ink, act_fill):
    return with_page(el("tabs-1", "tabs", (0, 0, 300, 40)), el("tabs-1.tab-1", "tab", (0, 0, 100, 40), "A", act_ink, state="active", fill=act_fill), el("tabs-1.tab-2", "tab", (100, 0, 200, 40), "B", ink(14, 400, "#444444")),
                     el("tabs-1.tab-3", "tab", (200, 0, 300, 40), "C", ink(14, 400, "#444444")))
# ---- NAV-7
def deep(h3, size3):
    return with_page(el("side-nav-1", "side-nav", (0, 0, 200, 600)), el("side-nav-1.link-1", "link", (0, 0, 200, 40), "A", ink(14), state="active"), el("side-nav-1.link-2", "link", (0, 40, 200, 80), "B", ink(14)),
                     el("side-nav-1.link-1.link-1", "link", (20, 80, 200, 80 + h3), "A1", ink(size3)))
# ---- NAV-8
def stepper(states):
    return with_page(el("stepper-1", "stepper", (0, 0, 300, 40)), *[el("stepper-1.step-%d" % (i + 1), "link" if s == "done" else "tab", (i * 100, 0, i * 100 + 90, 40), "Step", state={"done": "", "now": "active", "next": "disabled", "open": ""}[s]) for i, s in enumerate(states)])
# ---- NAV-9
detail = with_page(el("title-1", "title", text="Order 1"))
back = with_page(el("title-1", "title", text="Order 1"), el("button-1", "button", text="Back to overview"))
# ---- NAV-12 to 17
top_ok = with_page(el("top-bar-1", "top-bar", (0, 0, 1440, 56)))
top_low = with_page(el("banner-1", "section", (0, 0, 1440, 40)), el("top-bar-1", "top-bar", (0, 40, 1440, 96)))
side_ok = with_page(el("side-nav-1", "side-nav", (0, 0, 200, 900)))
side_mid = with_page(el("side-nav-1", "side-nav", (400, 0, 600, 300)))
bot_ok = with_page(el("bottom-nav-1", "bottom-nav", (0, 844, 390, 900)), h=900)
bot_hi = with_page(el("bottom-nav-1", "bottom-nav", (0, 100, 390, 160)), h=900)
path_ok = with_page(el("breadcrumb-1", "breadcrumb", (0, 20, 300, 40)), el("title-1", "title", (0, 60, 300, 100), "Customers"))
path_low = with_page(el("title-1", "title", (0, 60, 300, 100), "Customers"), el("breadcrumb-1", "breadcrumb", (0, 700, 300, 720)))
srch_top = with_page(el("search-1", "search", (0, 10, 300, 40)))
srch_low = with_page(el("search-1", "search", (0, 800, 300, 840)))
logo_first = with_page(el("top-bar-1", "top-bar", (0, 0, 1440, 56)), el("top-bar-1.logo-1", "logo", (10, 0, 90, 56)), el("top-bar-1.link-1", "link", (200, 0, 260, 56), "Plans"))
logo_mid = with_page(el("top-bar-1", "top-bar", (0, 0, 1440, 56)), el("top-bar-1.link-1", "link", (10, 0, 90, 56), "Plans"), el("top-bar-1.logo-1", "logo", (600, 0, 700, 56)))

tabs_in_page = with_page(*menu("side-nav", ["A", "B"]), *menu("tabs", ["Day", "Week"], "tabs-1", x=300))
# the case: a top bar of two pieces beside a side menu of three is neither a long menu nor two kinds of menu
two_piece_bar = with_page(el("top-bar-1", "top-bar", (0, 0, 1440, 56)), el("top-bar-1.link-1", "link", (0, 0, 80, 56), "Docs"), el("top-bar-1.link-2", "link", (80, 0, 160, 56), "Help"), *menu("side-nav", ["A", "B", "C"]))


def test_a_top_bar_of_two_pieces_is_not_a_second_kind_of_menu_and_the_limit_is_the_item_limit():
    facts = run("NAV-3", two_piece_bar)
    assert not [f for f in facts if f.holds is False], [(f.says, f.limit) for f in facts]
    count = [f for f in facts if f.ask == "count"]
    assert count and count[0].now == 3 and "5" in count[0].limit
    assert [f for f in facts if f.ask == "one"][0].now == 1


CASES = [
    ("NAV-1", "no logo", bare, full, lambda fs: bad_holds(fs, "logos or site names")),
    ("NAV-1", "no title", bare, full, lambda fs: bad_holds(fs, "Page name")),
    ("NAV-1", "no sections", bare, full, lambda fs: bad_holds(fs, "pressable items")),
    ("NAV-1", "no current mark", bare, full, lambda fs: bad_holds(fs, "marked as current")),
    ("NAV-1", "no search", bare, full, lambda fs: bad_holds(fs, "search fields")),
    ("NAV-2", "three mechanisms", three, one, lambda fs: any(f.now == 3 for f in says(fs, "ways to find"))),
    ("NAV-2", "path without links", crumb_bad, crumb_good, lambda fs: bad_holds(fs, "Path of")),
    ("NAV-3", "seven items", many, few, lambda fs: bad_holds(fs, "items in the main")),
    ("NAV-3", "tabs in the page are one level lower", tabs_in_page, mixed, lambda fs: not bad_holds(fs, "navigation patterns")),
    ("NAV-3", "three patterns", mixed, with_page(*menu("side-nav", ["A"])), lambda fs: bad_holds(fs, "navigation patterns")),
    ("NAV-3", "icon only", icon_only, few, lambda fs: bad_holds(fs, "icons with no label")),
    ("NAV-3", "long labels", long_labels, few, lambda fs: bad_holds(fs, "more than")),
    ("NAV-3", "delete among", danger, few, lambda fs: bad_holds(fs, "destructive items")),
    ("NAV-4", "eight utilities", bar(8), bar(3), lambda fs: bad_holds(fs, "utility items")),
    ("NAV-5", "one cue", tabs(ink(14, 400, "#333333"), ""), tabs(ink(14, 700, "#0044cc"), "#e8f0ff"), lambda fs: bad_holds(fs, "Current item differs")),
    ("NAV-7", "level 3 decays", deep(24, 11), deep(40, 14), lambda fs: bad_holds(fs, "Rows")),
    ("NAV-8", "no inert steps", stepper(["done", "now", "open"]), stepper(["done", "now", "next"]), lambda fs: bad_holds(fs, "coming steps")),
    ("NAV-8", "no current", stepper(["open", "open", "open"]), stepper(["done", "now", "next"]), lambda fs: bad_holds(fs, "steps,")),
    ("NAV-9", "orphan detail", detail, back, lambda fs: bad_holds(fs, "ways back")),
    ("NAV-12", "bar below a band", top_low, top_ok, lambda fs: bad_holds(fs, "Top bar")),
    ("NAV-13", "menu in the middle", side_mid, side_ok, lambda fs: bad_holds(fs, "from the left edge")),
    ("NAV-13", "short menu", side_mid, side_ok, lambda fs: any(f_.now < 0.9 for f_ in says(fs, "screen height"))),
    ("NAV-14", "bar too high", bot_hi, bot_ok, lambda fs: bad_holds(fs, "Bottom menu")),
    ("NAV-15", "path low", path_low, path_ok, lambda fs: any(f_.now > 0.5 for f_ in says(fs, "Path starts"))),
    ("NAV-15", "title above the path", path_low, path_ok, lambda fs: bad_holds(fs, "stand above the path")),
    ("NAV-16", "search low", srch_low, srch_top, lambda fs: any(f_.now > 0.5 for f_ in says(fs, "Search field"))),
    ("NAV-17", "logo in the middle", logo_mid, logo_first, lambda fs: bad_holds(fs, "Logo has")),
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
