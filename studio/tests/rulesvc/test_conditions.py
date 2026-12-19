import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import rulesvc
from rulesvc import conditions as C, read


def test_every_value_of_every_rule_appears_in_exactly_one_condition():
    seen = 0
    for card in rulesvc.list_rules():
        want = [v["id"] for v in rulesvc.get_rule(card["id"])["source"]["values"]]
        got = [c["value"] for c in C.conditions(card["id"])]
        assert sorted(got) == sorted(want) and len(set(got)) == len(got), card["id"]
        seen += len(got)
    assert seen >= 600


def test_a_sentence_has_a_part_a_place_a_figure_or_is_null():
    cs = C.conditions("AFFORD-6")
    assert cs and all(c["sentence"] is None or (c["where"] and c["measure"]) for c in cs)
    s = [c["sentence"] for c in cs if c["sentence"]]
    assert s
    assert any(c["where"] == "a phone" for c in cs)


def test_sentences_have_no_bracket_a_device_in_the_words_and_few_nulls():
    from rulesvc.parts import _names as _pn
    names = _pn(); cards = sorted(rulesvc.list_rules(), key=lambda c: -len(rulesvc.get_rule(c["id"])["source"]["values"]))[:20]
    n = none = 0
    for c in cards:
        for cond in C.conditions(c["id"]):
            n += 1; none += cond["sentence"] is None
            if cond["sentence"]:
                assert "(" not in cond["sentence"], cond["sentence"]
                says = (names.get(cond["value"], {}).get("name", "") + " " + names.get(cond["value"], {}).get("says", "")).lower()
                if "any screen" in cond["sentence"]: assert not any(__import__("re").search(rx, says) for rx, _ in C.DEVICE_WORDS), (cond["value"], says)
    assert none * 10 <= n, (none, n)
    s6 = {c["value"]: c for c in C.conditions("SPACE-6")}
    assert "accept" in s6["spaceOppositeGap"]["sentence"] and "deny" in s6["spaceOppositeGap"]["sentence"]
    assert "desktop with a pointer" in s6["spacePointerFloor"]["where"] or "pointer" not in (names.get("spacePointerFloor", {}).get("says", "") + names.get("spacePointerFloor", {}).get("name", "")).lower()


def test_decimals_and_ratios_read_with_their_own_figure():
    sents = [c["sentence"] for r in ("COLOR-6", "TYPE-5") for c in C.conditions(r)]
    assert any("4.5:1" in s for s in sents) and any("3:1" in s for s in sents)
    assert not any("×" in s or ":1 :1" in s for s in sents)
    assert not any(s.startswith("Text is") for s in sents)


def test_every_value_of_every_rule_has_a_whole_sentence():
    import re, collections
    none = colon = 0; n = 0
    for card in rulesvc.list_rules():
        seen = collections.defaultdict(list)
        for c in C.conditions(card["id"]):
            n += 1; s = c["sentence"]
            assert s is not None, (card["id"], c["value"])                                          # no value without a sentence
            assert ": " not in s, s                                                                  # no label, colon and figure
            assert not (s.startswith("Text is") and not re.search(r"text|font|type|size", (c["measure"] + c["name"]).lower())), (card["id"], s)
            assert len(s.split()) >= 4 and s[0].isupper(), s
            seen[re.sub(r"[\d.:/ ×–-]+(px|pt|ms|s|em|rem|%|°)?", "#", s)].append(s)
        for k, v in seen.items():
            assert len(v) == 1, (card["id"], v)     # two sentences of one rule that differ only in the figure
    assert n >= 700


def test_the_fill_of_a_sentence_keeps_its_sign_its_noun_and_its_unit():
    import re
    from rulesvc import sentences as S
    every = {c["value"]: (r["id"], c) for r in rulesvc.list_rules() for c in C.conditions(r["id"])}
    for vid, (rid, c) in every.items():
        s = c["sentence"]; assert s and not s.endswith("."), (rid, s)                                   # no final full stop: they stand as lines of a list
        assert not re.search(r"(within|at most|at least|exactly|about|under) \d+(\.\d+)? to \d", s), (rid, s)   # a range has no sign word; a sign takes one bound
        assert c["template"] and set(c["fill"]) == {"sign", "value"}
        assert S.render(c["template"], c["fill"]["sign"], c["fill"]["value"]) == s                       # the page can fill the template again
    one = [c["sentence"] for c in every.values() and [x for _, x in every.values()] if re.search(r"\b1 ", c["sentence"])]
    assert not [s for s in one if re.search(r"\b1 (kinds|sentences|ways|steps|lines|items|colours|levels)\b", s)]
    assert S.render("A card has {sign} {value} kinds of noise", "at most", "1") == "A card has at most 1 kind of noise"
    assert S.render("It differs in {sign} {value} visual ways", "at least", "1") == "It differs in at least 1 visual way"
    assert S.render("A card has {sign} {value} kinds", "at least", "2") == "A card has at least 2 kinds"
    assert S.prepare("between", [[1, 5]], "words", "within", "1 to 5") == ("", "1 to 5")
    assert S.prepare("atMost", [[4, 6]], "", "at most", "4 to 6") == ("at most", "6")
    assert S.prepare("atLeast", [[1, 75, 2]], "", "at least", "1.75 to 2") == ("at least", "1.75")
    assert S.prepare("atMost", [[70]], "%", "at most", "70") == ("at most", "70%")
    assert S.prepare("atLeast", [[60]], "%", "at least", "60") == ("at least", "60%")
    assert S.prepare("about", [[40]], "°", "about", "40") == ("about", "40°")
    assert S.prepare("exactly", [[0]], "px", "exactly", "0") == ("exactly", "0 px")
    assert S.prepare("exactly", [[1440, 900]], "px", "exactly", "1440x900") == ("exactly", "1440x900 px")
    assert S.prepare("atLeast", [[2]], "s", "at least", "2", "takes {sign} {value} seconds") == ("at least", "2")      # the template already says the unit


def test_the_place_is_never_wider_than_the_scope_and_the_words_of_the_craft_are_explained():
    import re
    from rulesvc import read as RD
    vals = RD.values(); wide = []
    for r in rulesvc.list_rules():
        for c in C.conditions(r["id"]):
            sc = vals[c["value"]]["scope"]; s = c["sentence"]
            if sc == "phone" and re.search(r"touch screen|any screen|tablet|desktop", s): wide.append(s)
            if sc == "appScreen" and re.search(r"web page|any screen", s): wide.append(s)
            if sc == "page" and re.search(r"app screen|any screen", s): wide.append(s)
    assert not wide, wide
    s = {c["value"]: c["sentence"] for c in C.conditions("FEED-12")}
    assert "at most about 8" in s["feedStaggeredItemsMax"]
    assert "about 1 second" in {c["value"]: c["sentence"] for c in C.conditions("FEED-4")}["feedBlankMax"]
    assert "phone" in {c["value"]: c["sentence"] for c in C.conditions("SPACE-1")}["spaceSpaciousHeadingGapPhone"]


# the 18 hand-written sentences that must match the Lean text: number, value, the wrong wording, what the right sentence holds, what it must not hold
AUDIT = [
    (114, "colorFieldReach", "A picked colour field covers 40 to 60 percent of the top of the screen before fading", ["the top 40 to 60 percent of the screen"], ["of the top of"]),
    (127, "colorInkNever", "Text on any screen is #000 pure black", ["never"], []),
    (141, "colorMidToneFill", "A strong colour fill without text stays 60 to 85% in lightness", ["carries text", "fault"], ["without text"]),
    (183, "copyLabelWordsMax", "A label on an app screen holds at most 3 without counting its number", ["3 words"], []),
    (184, "copySentenceLabelsMax", "An app screen holds at most 0 that read as a complete sentence", ["labels"], []),
    (225, "dataRelativeTimeDays", "A date is written as time ago for an age of at most 7", ["7 days"], []),
    (232, "dataSeriesSplitLimit", "A chart splits into several small charts when it crosses at most 6 lines", ["more than 5 to 6"], ["at most"]),
    (238, "dataDayStepSpan", "A time chart steps by days for a span of about 120", ["120 days"], []),
    (255, "densRareControlsFullWeightMax", "It is a fault when 1 or more rarely used controls look as strong as everyday ones", ["at most 1"], ["1 or more"]),
    (321, "errCancelSeconds", "A canceled task stops at most 2 seconds", ["cancel takes effect within 2 seconds"], ["task stops"]),
    (344, "feedClsPass", "A page shift during loading is 0 / 0/0/1", ["under 0.1"], ["0/0/1"]),
    (423, "gestHueCountMax", "A single category uses 6 to 7 distinct colours", ["up to 6 or 7"], []),
    (450, "typoWeightsHeavy", "Headings and text on an app screen use font weights of 400 and 500, the normal and medium thicknesses", ["700"], []),
    (468, "layFocalPointsMax", "It is a fault when 3 or more strong focal points sit outside the reading path", ["at most 3"], ["3 or more"]),
    (498, "layTabletViewports", "A tablet screen is checked for cut boxes at a window size of 820×1180 px", ["820×1180 px", "768×1024 px"], []),
    (558, "perfPixelRatioMax", "A canvas effect draws at a sharpness of at most 2", ["2 times"], ["sharpness"]),
    (630, "tableMidPosToOffset", "The most important item in a list never sits within 2 places from the end", ["never", "3 through"], ["within 2 places"]),
    (655, "typoLightAccentRolesMax", "An app screen gives an extra bold weight to at most 1 kind of text element", ["600"], ["extra bold"]),
]


def test_the_eighteen_audited_sentences_match_their_lean_text_and_the_old_wording_fails_the_same_check():
    from rulesvc import read as RD
    vals = RD.values(); got = {}
    for _, vid, _, _, _ in AUDIT:
        got[vid] = [c["sentence"] for r in vals[vid]["rules"] for c in C.conditions(r) if c["value"] == vid][0]
    def ok(s, must, never): return all(m in s for m in must) and not any(n in s for n in never)
    for n, vid, wrong, must, never in AUDIT:
        assert not ok(wrong, must, never), (n, vid, "the old wording passes the check, so the check cannot fail")
        assert ok(got[vid], must, never), (n, vid, got[vid])
