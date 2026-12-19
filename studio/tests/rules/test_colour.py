"""Colour rules: the entry of every rule of the subject, and each fact function on a hand-made screen with the fault and one without it.
Also holds the small builders and the shape checks that the other four test files of this group import."""
import re
from pathlib import Path

import pytest

from engine.rules import colour
from engine.tagged import Element, Ink, Screen

RULES_DIR = Path(__file__).resolve().parents[3] / "rules"

# The limits are the real ones of engine/limits.py: the ids that the rules cite in the Lean source.

def E(id, kind, box, text="", size=14, colour_="#222222", ground="#ffffff", fill="", border="", state="", parent="", like="",
      level="atom", radius=None, weight=400, contrast=0.0, lines=1):
    ink = Ink(size=size, weight=weight, colour=colour_, ground=ground, contrast=contrast, lines=lines) if (text or colour_ != "#222222" or size != 14 or kind in ("icon", "dot")) else None
    if kind == "icon" and ink:
        ink.size = size
    return Element(id=id, kind=kind, name=kind, level=level, box=tuple(box), parent=parent, like=like, text=text, ink=ink, fill=fill,
                   border=border, radius=radius, state=state)


def SC(*els, w=1280, h=800, device="desktop"):
    return Screen(width=w, height=h, device=device, elements=list(els))


def pick(facts, start):
    hit = [f for f in facts if f.says.startswith(start)]
    assert hit, "no fact starting with %r in %s" % (start, [f.says for f in facts])
    return hit[0]


def subject_ids(*files):
    out = set()
    for f in files:
        out |= set(re.findall(r"^### ([A-Z]+-\d+) ", (RULES_DIR / f).read_text(), re.M))
    return out


def shape(rules):
    """The entries keep the form of DECIDE.md."""
    for rid, r in rules.items():
        assert set(r) - {"say"} == {"seen", "about", "ask", "facts", "fix", "kept"}, rid
        assert len(r["fix"]) <= 70 and len(r["kept"]) <= 60, rid
        assert not re.search(r"[A-Z]{2,}-\d+", r["fix"] + r["kept"]), rid
        if r["seen"] == "still":
            assert r["ask"] and (r["facts"] is None or callable(r["facts"])), rid
            for a in r["ask"]:
                assert set(a) >= {"key", "q", "yes", "no"} and len(a["key"]) > 0, rid
                for k in ("q", "yes", "no"):
                    assert len(a[k]) <= 220, (rid, k)
                    assert not re.search(r"[A-Z]{2,}-\d+|—|–| - ", a[k]), (rid, k)
                assert a["q"].endswith("?"), rid
            assert len({a["key"] for a in r["ask"]}) == len(r["ask"]), rid
        else:
            assert 3 <= len(r["seen"].split()) <= 8, rid
            assert r["ask"] == [] and r["facts"] is None and r["about"] == (), rid
        for text in (r["fix"], r["kept"]):
            assert "—" not in text and "–" not in text


def no_raise_on_empty(rules):
    empty = SC()
    for rid, r in rules.items():
        if callable(r["facts"]):
            assert r["facts"](empty) == [], rid


def fact_shape(rules, screens):
    """Every fact that a function gives has at most 90 characters, at most 12 ids and a word for its prop."""
    props = set("size weight colour ground contrast leading measure align gap inset edge width height order count words fill border radius shadow icon state place kind add remove".split()) | {""}
    for rid, r in rules.items():
        if callable(r["facts"]):
            for s in screens:
                for f in r["facts"](s):
                    assert len(f.says) <= 90 and len(f.at) <= 12 and f.prop in props, (rid, f)
                    if f.limit and not f.limit.startswith("about"):
                        assert f.holds is not None, (rid, f)


SUBJECT = subject_ids("color-and-shade-systems.md")


def test_entries_are_the_rules_of_the_subject():
    assert set(colour.RULES) == SUBJECT
    assert len(SUBJECT) == 15


def test_shape_and_empty_screen():
    shape(colour.RULES)
    no_raise_on_empty(colour.RULES)


def test_still_and_not_still():
    still = {r for r, v in colour.RULES.items() if v["seen"] == "still"}
    assert still == {"COLOR-%d" % i for i in (2, 3, 5, 6, 7, 8, 9, 10, 11, 12)}


# ---- COLOR-2 ----

def test_color_2():
    bad = SC(*[E("a%d" % i, "card", (0, 0, 10, 10), fill=c, level="molecule") for i, c in
               enumerate(["#f5f5f5", "#e4e4e4", "#cccccc", "#aaaaaa", "#888888", "#666666"])])
    good = SC(E("a", "card", (0, 0, 10, 10), fill="#f5f5f5"), E("b", "card", (0, 0, 10, 10), fill="#f4f4f4"),
              E("c", "divider", (0, 0, 10, 1), fill="#dddddd"), E("t", "body", (0, 0, 9, 9), "x", colour_="#222222"))
    f = pick(colour.RULES["COLOR-2"]["facts"](bad), "Greys in use")
    assert f.now == 6 and f.holds is None and f.limit == ""
    g = pick(colour.RULES["COLOR-2"]["facts"](good), "Greys in use")
    assert g.now == 3


# ---- COLOR-3 ----

def _chips(n, colour_):
    return [E("list-1.item-%d.badge-1" % i, "badge", (0, i * 20, 40, i * 20 + 16), "x", fill=colour_, parent="list-1.item-%d" % i) for i in range(n)]


def test_color_3():
    bad = SC(E("b1", "button-primary", (0, 0, 80, 30), "Go", fill="#2255dd"), E("b2", "link", (0, 40, 80, 60), "a", colour_="#22aa44"),
             E("b3", "card", (0, 70, 80, 90), fill="#ee7711", level="molecule"), E("b4", "title", (0, 100, 80, 120), "c", colour_="#aa22cc"),
             E("b5", "icon", (0, 130, 20, 150), colour_="#dd2222", size=20))
    good = SC(E("b1", "button-primary", (0, 0, 80, 30), "Go", fill="#2255dd"), E("b2", "tag", (0, 40, 80, 60), "a", fill="#22aa44"),
              E("b5", "icon", (0, 130, 20, 150), colour_="#888888", size=20))
    fb = colour.RULES["COLOR-3"]["facts"](bad)
    assert pick(fb, "Accent hues").now == 5 and pick(fb, "Accent hues").holds is False
    assert pick(fb, "Accent hues").at == ["b4", "b5"]
    assert pick(fb, "Coloured tags").now == 1
    fg = colour.RULES["COLOR-3"]["facts"](good)
    assert pick(fg, "Accent hues").now == 1 and pick(fg, "Accent hues").holds is True    # a state colour on a tag is not an accent


def test_color_3_every_line_marked():
    items = []
    for i in range(3):
        items.append(E("list-1.item-%d" % i, "list-item", (0, i * 20, 200, i * 20 + 18), like="list-1.item", level="molecule"))
        items.append(E("list-1.item-%d.badge-1" % i, "badge", (0, i * 20, 20, i * 20 + 10), fill="#22aa44", parent="list-1.item-%d" % i))
    f = pick(colour.RULES["COLOR-3"]["facts"](SC(*items)), "Lines of one set")
    assert f.now == 3 and "3 of 3" in f.says


# ---- COLOR-5 ----

def test_color_5():
    bad = SC(E("t1", "body", (0, 0, 50, 10), "a", size=16, colour_="#000000"), E("t2", "body", (0, 20, 50, 30), "b", colour_="#555555"),
             E("t3", "body", (0, 40, 50, 50), "c", colour_="#777777"), E("t4", "body", (0, 60, 50, 70), "d", colour_="#999999"),
             E("t5", "body", (0, 80, 50, 90), "e", colour_="#bbbbbb"))
    good = SC(E("t1", "body", (0, 0, 50, 10), "a", size=16, colour_="#1b2230"), E("t2", "body", (0, 20, 50, 30), "b", colour_="#4a5568"),
              E("t3", "body", (0, 40, 50, 50), "c", colour_="#8a94a6"))
    fb = colour.RULES["COLOR-5"]["facts"](bad)
    assert pick(fb, "Text in pure black").now == 1 and pick(fb, "Text in pure black").holds is False
    assert pick(fb, "Text tiers").now == 5
    assert "flat greys: 4 of 4" in pick(fb, "Median tint").says and pick(fb, "Median tint").holds is None
    fg = colour.RULES["COLOR-5"]["facts"](good)
    assert pick(fg, "Text in pure black").holds is True and pick(fg, "Text tiers").now == 3
    assert not [f for f in fg if f.says.startswith("Median tint")]


# ---- COLOR-6 ----

def test_color_6():
    bad = SC(E("t1", "body", (0, 0, 50, 10), "a", colour_="#aaaaaa", ground="#ffffff"),
             E("t2", "badge", (0, 20, 50, 40), "ok", colour_="#ffffff", fill="#22aa44", ground="#22aa44", level="atom"))
    good = SC(E("t1", "body", (0, 0, 50, 10), "a", colour_="#222222", ground="#ffffff"),
              E("t2", "badge", (0, 20, 50, 40), "ok", colour_="#14532d", fill="#dcfce7", ground="#dcfce7"))
    fb = colour.RULES["COLOR-6"]["facts"](bad)
    f = pick(fb, "Lowest contrast, normal")
    assert f.holds is False and 2.0 < f.now < 2.5 and f.at[0] == "t2" or f.at[0] == "t1"
    assert pick(fb, "Solid saturated labels").now == 1
    fg = colour.RULES["COLOR-6"]["facts"](good)
    assert pick(fg, "Lowest contrast, normal").holds is True
    assert pick(fg, "Solid saturated labels").now == 0


def test_color_6_large_text_has_its_own_floor():
    s = SC(E("t1", "title", (0, 0, 300, 40), "Big", size=32, colour_="#888888", ground="#ffffff"))
    f = colour.RULES["COLOR-6"]["facts"](s)
    assert len(f) == 1 and f[0].says.startswith("Lowest contrast, large") and f[0].holds is True


def test_a_fact_with_no_limit_has_no_verdict(monkeypatch):
    monkeypatch.setattr(colour, "limits", lambda rid: {})
    f = colour.RULES["COLOR-6"]["facts"](SC(E("t1", "body", (0, 0, 50, 10), "a", colour_="#aaaaaa")))
    assert f and f[0].limit == "" and f[0].holds is None


# ---- COLOR-7 ----

def test_color_7():
    bad = SC(E("s1", "badge", (0, 0, 30, 14), fill="#22aa44"), E("s2", "badge", (40, 0, 70, 14), fill="#dd3322"))
    good = SC(E("g1", "group", (0, 0, 200, 20), level="molecule"),
              E("s1", "badge", (0, 0, 60, 14), "Up", fill="#22aa44", colour_="#ffffff"),
              E("s2", "badge", (80, 0, 140, 14), "Down", fill="#223a99", colour_="#ffffff"))
    fb = colour.RULES["COLOR-7"]["facts"](bad)
    assert pick(fb, "Colour marks with no").now == 2
    assert pick(fb, "Closest state colours").now < 15
    fg = colour.RULES["COLOR-7"]["facts"](good)
    assert pick(fg, "Colour marks with no").now == 0
    assert pick(fg, "Closest state colours").now > 30


# ---- COLOR-8 ----

def test_color_8():
    bad = SC(E("l1", "link", (0, 0, 40, 10), "a", colour_="#2255dd"), E("b1", "badge", (0, 20, 40, 30), "x", fill="#2255dd"),
             E("d1", "divider", (0, 40, 40, 41), fill="#2255dd"), E("p1", "plot-bars", (0, 50, 40, 90), fill="#2255dd"))
    good = SC(E("l1", "link", (0, 0, 40, 10), "a", colour_="#2255dd"), E("b1", "badge", (0, 20, 40, 30), "x", fill="#e0a010"))
    assert pick(colour.RULES["COLOR-8"]["facts"](bad), "Hues that do more").now == 1
    assert pick(colour.RULES["COLOR-8"]["facts"](good), "Hues that do more").now == 0


def test_color_8_same_job_different_look_and_hue_gap():
    a = E("bar.b1", "button", (0, 0, 60, 30), "A", fill="#2255dd", like="bar.b", radius=4)
    b = E("bar.b2", "button", (70, 0, 130, 30), "B", fill="#2255dd", like="bar.b", radius=16)
    f = pick(colour.RULES["COLOR-8"]["facts"](SC(a, b)), "Controls of one set")
    assert f.now == 2
    main = E("m", "button-primary", (0, 0, 60, 30), "Go", fill="#2255dd")
    near = E("n", "badge", (0, 40, 40, 50), "x", fill="#2a60d0")
    far = E("f", "badge", (0, 60, 40, 70), "x", fill="#dd3322")
    assert pick(colour.RULES["COLOR-8"]["facts"](SC(main, near)), "Closest state hue").holds is False
    assert pick(colour.RULES["COLOR-8"]["facts"](SC(main, far)), "Closest state hue").holds is True


# ---- COLOR-9 ----

def test_color_9():
    photo = E("image-1", "image", (0, 0, 600, 300), level="atom")
    bad = SC(photo, E("t", "title", (20, 20, 300, 60), "Hello", colour_="#ffffff", ground="#d0d0d0"))
    good = SC(photo, E("t", "title", (20, 20, 300, 60), "Hello", colour_="#ffffff", ground="#202020"))
    outside = SC(photo, E("t", "title", (20, 400, 300, 440), "Hello", colour_="#ffffff", ground="#d0d0d0"))
    assert pick(colour.RULES["COLOR-9"]["facts"](bad), "Lowest contrast").holds is False
    assert pick(colour.RULES["COLOR-9"]["facts"](good), "Lowest contrast").holds is True
    assert colour.RULES["COLOR-9"]["facts"](outside) == []


# ---- COLOR-10 ----

def test_color_10():
    t = lambda g: E("t", "body", (0, 0, 50, 10), "a", ground=g)
    bad = SC(t("#faf7f2"), E("c", "card", (10, 10, 100, 100), fill="#ffffff", level="molecule"))
    good = SC(t("#ffffff"), E("c", "card", (10, 10, 100, 100), fill="#f8f8f8", level="molecule"))
    fb = colour.RULES["COLOR-10"]["facts"](bad)
    assert "#faf7f2" in fb[0].says and "tint 44%" in fb[0].says and pick(fb, "White cards").now == 1
    fg = colour.RULES["COLOR-10"]["facts"](good)
    assert "tint 0%" in fg[0].says and len(fg) == 1


# ---- COLOR-11 ----

def test_color_11():
    bad = SC(E("b", "button-primary", (0, 0, 80, 30), "Go", fill="#6366f1"))
    good = SC(E("b", "button-primary", (0, 0, 80, 30), "Go", fill="#16a34a"))
    f = pick(colour.RULES["COLOR-11"]["facts"](bad), "Hue of the main action")
    assert f.now == 239 and f.holds is False
    assert pick(colour.RULES["COLOR-11"]["facts"](good), "Hue of the main action").holds is True


# ---- COLOR-12 ----

def test_color_12():
    flat = SC(E("t", "body", (0, 0, 50, 10), "a", colour_="#eeeeee", ground="#0e1116"),
              E("c", "card", (10, 10, 100, 100), fill="#0e1116", level="molecule", parent="p"),
              E("p", "panel", (0, 0, 300, 300), fill="#0e1116", level="organism"))
    stepped = SC(E("t", "body", (0, 0, 50, 10), "a", colour_="#eeeeee", ground="#0e1116"),
                 E("p", "panel", (0, 0, 300, 300), fill="#0e1116", level="organism"),
                 E("c", "card", (10, 10, 100, 100), fill="#171b22", level="molecule", parent="p"),
                 E("d", "popover", (20, 20, 90, 90), fill="#20262f", level="molecule", parent="c"))
    assert pick(colour.RULES["COLOR-12"]["facts"](flat), "Raised layers").now == 1
    fs = colour.RULES["COLOR-12"]["facts"](stepped)
    assert pick(fs, "Raised layers").now == 0 and pick(fs, "Surface tones").now == 3 and pick(fs, "Lowest text contrast").holds is True
    assert colour.RULES["COLOR-12"]["facts"](SC(E("t", "body", (0, 0, 50, 10), "a"))) == []


def test_fact_shape():
    fact_shape(colour.RULES, [SC(E("t", "body", (0, 0, 5, 5), "a", colour_="#999999"), E("b", "badge", (0, 0, 9, 9), fill="#22aa44"))])


def test_every_limit_that_the_files_ask_for_is_in_the_typed_values():
    """A value id that is misspelled would give a fact with no limit and no error: read every call in the five files."""
    from engine.limits import limit_info
    root = Path(colour.__file__).parent
    asked = 0
    for name in ("colour", "actions", "overlays", "forms", "empty"):
        for block in re.split(r"\n(?=def )", (root / (name + ".py")).read_text()):
            rid = re.search(r'rid = "([A-Z]+-\d+)"', block)
            for who, value in re.findall(r'\blim\((rid|"[A-Z]+-\d+"), "(\w+)"', block):
                rule = rid.group(1) if who == "rid" else who.strip('"')
                assert value in limit_info(rule), (name, rule, value)
                asked += 1
    assert asked >= 30


BANNED = "hierarchy affordance emphasis quiet treatment pattern semantic scale grid token primary secondary surface density rhythm should ensure consider".split()
LIMITS_OF_TEXT = {"name": 42, "now": 110, "now0": 110, "do": 120, "done": 60, "why": 90}


def text_shape(rules):
    """The five parts of a change and the rule sentence: lengths, banned words, short sentences, slots only from the list."""
    for rid, r in rules.items():
        if r["seen"] != "still":
            continue
        assert 0 < len(r["say"]) <= 110, rid
        assert not re.search(r"[A-Z]{2,}-\d+", r["say"]), rid
        for a in r["ask"]:
            for k, n in LIMITS_OF_TEXT.items():
                assert 0 < len(a[k]) <= n, (rid, a["key"], k, len(a[k]))
            for k in ("name", "now", "now0", "do", "done", "why"):
                for w in re.findall(r"[a-z]+", a[k].lower()):
                    assert w not in BANNED, (rid, a["key"], k, w)
                for sentence in re.split(r"(?<=[.!?:])\s+", a[k]):
                    assert len(sentence.split()) <= 16, (rid, a["key"], k, sentence)
                assert "—" not in a[k] and "–" not in a[k]
            assert not re.search(r"\{", a["name"] + a["now0"]), (rid, a["key"])
            assert set(re.findall(r"\{(\w+)\}", a["now"] + a["do"] + a["done"])) <= {"n", "at", "now", "want", "main"}, (rid, a["key"])
            if re.search(r"\{", a["now"]):
                assert a["from"], (rid, a["key"])


def test_text_of_the_changes():
    text_shape(colour.RULES)


def test_color_5_thin_small_text_is_not_called_pure_black():
    small = SC(E("t1", "body", (0, 0, 50, 10), "a", size=12, colour_="#000000"), E("t2", "body", (0, 20, 50, 30), "b", size=12, colour_="#333333"))
    assert not [f for f in colour.RULES["COLOR-5"]["facts"](small) if f.says.startswith("Text in pure black")]
    near = SC(E("t1", "body", (0, 0, 50, 10), "a", size=16, colour_="#0a0a0a"))
    assert pick(colour.RULES["COLOR-5"]["facts"](near), "Text in pure black").now == 0
    edge = SC(E("t1", "body", (0, 0, 50, 10), "a", size=16, colour_="#010101"))
    assert pick(colour.RULES["COLOR-5"]["facts"](edge), "Text in pure black").now == 1


def test_color_8_speaks_only_where_two_jobs_are_told_for_sure():
    # a shape and a text of unknown kind in one hue: no job is sure, so no fact
    guess = SC(E("x1", "text-block", (0, 0, 40, 10), "a", colour_="#2255dd"), E("x2", "section", (0, 20, 40, 30), fill="#2255dd"))
    assert not [f for f in colour.RULES["COLOR-8"]["facts"](guess) if f.says.startswith("Hues that do more")]
    # an icon inside a button takes the job of the button, so it is no second job
    one_job = SC(E("b1", "button", (0, 0, 40, 10), "go", fill="#2255dd"), E("b1.i", "icon", (0, 0, 10, 10), fill="#2255dd", parent="b1"),
                 E("d1", "badge", (0, 20, 40, 30), "x", fill="#e0a010"))
    assert pick(colour.RULES["COLOR-8"]["facts"](one_job), "Hues that do more").now == 0


def test_color_5_gives_the_near_black_value_and_color_8_names_the_colour_that_stays():
    black = SC(E("t1", "body", (0, 0, 50, 10), "a", size=16, colour_="#000000"))
    f = pick(colour.RULES["COLOR-5"]["facts"](black), "Text in pure black")
    assert f.want and f.want[0].startswith("#") and f.want[0] != "#000000"
    mixed = SC(E("l1", "link", (0, 0, 40, 10), "a", colour_="#2255dd"), E("b1", "badge", (0, 20, 40, 30), "x", fill="#2255dd"))
    g = pick(colour.RULES["COLOR-8"]["facts"](mixed), "Hues that do more")
    assert g.main == ["l1"] and g.at == ["b1"]
