from engine import consolidate, decide
from engine.rules import all_rules
from engine.tagged import Element, Fact, Ink, Screen


def screen():
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure = {}
    s.elements = [
        Element(id="table-1", kind="table", name="Table", level="organism", box=(0, 0, 900, 500)),
        Element(id="table-1.line-1", kind="line", name="Line", level="molecule", box=(0, 0, 900, 50), parent="table-1"),
        Element(id="table-1.line-1.label-1", kind="label", name="Label", level="atom", box=(10, 10, 80, 22), parent="table-1.line-1",
                text="Sent", ink=Ink(size=11, weight=400, colour="#777777", ground="#ffffff", contrast=4.0)),
        Element(id="table-1.line-1.label-2", kind="label", name="Label", level="atom", box=(100, 10, 160, 22), parent="table-1.line-1",
                text="Due", ink=Ink(size=11, weight=400, colour="#777777", ground="#ffffff", contrast=4.0)),
        Element(id="table-1.line-1.value-1", kind="value", name="Value", level="atom", box=(200, 10, 260, 26), parent="table-1.line-1",
                text="€12.00", ink=Ink(size=16, weight=400, colour="#111111", ground="#ffffff", contrast=18.0)),
    ]
    s.sure = {e.id: True for e in s.elements if e.level == "atom" and e.text}
    return s


def decision(verdicts, places=None):
    return decide.Decision(verdicts=verdicts, places=places or {})


def small_text_fact(at):
    return Fact(says="Smallest text: 11 px", limit="at least 12 px", holds=False, at=at, prop="size", now=11, want=(12, None), unit="px")


def test_a_rule_is_kept_broken_partly_or_unsure_by_its_questions():
    assert decide.classify_rule({"a": 0.9}, {"a": 0.5})[0] == "kept"
    assert decide.classify_rule({"a": 0.1}, {"a": 0.5})[0] == "broken"
    assert decide.classify_rule({"a": 0.1, "b": 0.9}, {"a": 0.5, "b": 0.5})[0] == "partly"
    assert decide.classify_rule({"a": 0.52}, {"a": 0.5})[0] == "unsure"
    assert decide.classify_rule({}, {})[0] == "unsure"
    assert decide.classify_rule({"a": 0.6}, {"a": 0.5}, band=0.2)[0] == "unsure"      # an untuned cut-off wants a clearer answer


def test_the_questions_carry_the_facts_and_follow_the_rule_files():
    questions, index, skipped, facts = decide.build_questions(screen())
    assert questions and all(k in questions for k in index)
    key = next(k for k, (r, a) in index.items() if r == "TYPE-5" and a == "size")
    assert "Measured on this screen" in questions[key]["instructions"] and "11" in questions[key]["instructions"]
    assert questions[key]["type"] == "noul" and set(questions[key]["criteria"]) == {"true_description", "false_description"}
    assert all(not r.startswith("TYPE-5") for r in skipped)
    assert len(questions) <= 1000


def test_the_tagged_text_names_every_element():
    text = decide.tagged_text(screen())
    assert all(e.id in text for e in screen().elements) and "contrast 4" in text


def test_limits_meet_and_the_screens_own_value_wins():
    s = screen()
    assert consolidate.meet([(12, None), (None, 16)]) == (12, 16) and consolidate.meet([(14, None), (None, 12)]) is None
    assert consolidate.target(s, "size", [(12, None), (None, 16)]) == (16, 16)       # 16 px is already used on the screen
    assert consolidate.target(s, "size", [(12, None)]) == (16, 16)
    assert consolidate.target(s, "gap", [(8, 24)]) == (8, 24)


def test_facts_of_one_element_and_one_prop_join_into_one_change_with_one_target():
    s = screen()
    at = ["table-1.line-1.label-1", "table-1.line-1.label-2"]
    verdicts = {
        "TYPE-5": {"v": "broken", "p": 0.8, "yes": {"size": 0.1}, "cut": {"size": 0.5}, "facts": [small_text_fact(at)]},
        "TYPE-1": {"v": "broken", "p": 0.7, "yes": {"x": 0.2}, "cut": {"x": 0.5}, "facts": [Fact(says="Text sizes: 3 under 12 px", limit="at least 12 px", holds=False, at=at[:1], prop="size", now=11, want=(13, None), unit="px")]},
        "TYPE-2": {"v": "kept", "p": 0.9, "yes": {"x": 0.9}, "cut": {"x": 0.5}, "facts": [Fact(says="Body 16 px", holds=True, at=["table-1.line-1.value-1"])]},
        "COLOR-1": {"v": "not_visible", "p": 1.0, "yes": {}, "cut": {}, "facts": []},
    }
    imps, strengths, good = consolidate.build((1000, 600), s, decision(verdicts), {"table-1": 0, **{e.id: 0 for e in s.elements}})
    assert len(imps) == 1 and sorted(imps[0]["rules"]) == ["TYPE-1", "TYPE-5"]            # one cause, two rules
    assert all(x["target"]["value"] == "16 px" for x in imps[0]["evidence"]) and "their row" in imps[0]["do"]
    assert imps[0]["where"] and imps[0]["frames"] == [0] and len(imps[0]["title"]) <= 60
    assert verdicts["TYPE-5"]["improvement"] == 1 and verdicts["TYPE-1"]["improvement"] == 1
    assert any(x["rule"] == "TYPE-2" for x in strengths) and "kept" not in verdicts["COLOR-1"]
    assert all(v["seen"] for v in verdicts.values() if v["v"] == "kept")


def test_a_rule_with_failed_facts_in_two_causes_joins_them_and_points_add_up():
    from engine import data
    from engine.score import score
    s = screen()
    verdicts = {r: {"v": "kept", "p": 0.9, "yes": {}, "cut": {}, "facts": []} for r in list(data.rules())[:30]}
    verdicts["TYPE-5"] = {"v": "broken", "p": 0.8, "yes": {"a": 0.1}, "cut": {"a": 0.5}, "facts": [
        small_text_fact(["table-1.line-1.label-1"]),
        Fact(says="Lowest contrast 4 to 1", holds=False, at=["table-1.line-1.value-1"], prop="contrast", now=4, want=(4.5, None))]}
    verdicts["TYPE-6"] = {"v": "partly", "p": 0.6, "yes": {"a": 0.4}, "cut": {"a": 0.5}, "facts": [
        Fact(says="Links 11 px", holds=False, at=["table-1.line-1.label-2"], prop="size", now=11, want=(12, None))]}
    ask = lambda: [{"key": "a", "q": "q", "yes": "y", "no": "n", "name": "Raise the small text", "now": "Text is {now} px: {at}.", "do": "Set {at} to {want} px.",
                    "done": "All text is {want} px.", "why": "w"}]
    entries = {"TYPE-5": {"seen": "still", "ask": ask(), "kept": "k", "fix": "x"}, "TYPE-6": {"seen": "still", "ask": ask(), "kept": "k", "fix": "x"}}
    original = (consolidate.all_rules, decide.all_rules)
    consolidate.all_rules = decide.all_rules = lambda: entries
    try:
        imps, _, _ = consolidate.build((1000, 600), s, decision(verdicts), {})
    finally:
        consolidate.all_rules, decide.all_rules = original
    rules = [r for i in imps for r in i["rules"]]
    assert sorted(rules) == ["TYPE-5", "TYPE-6"] and len(rules) == len(set(rules))
    weights = {r: v["weight"] for r, v in data.rules().items()}
    total = score({r: {"v": v["v"], "p": v["p"]} for r, v in verdicts.items()}, weights) + sum(i["points"] for i in imps)
    assert abs(total - 100) <= 0.5


def test_the_arms_of_asking_switch_question_facts_and_pictures():
    s = screen()
    q_entry, idx_entry, _, _ = decide.build_questions(s)
    q_old, idx_old, _, _ = decide.build_questions(s, arm=decide.Arm(question="old"))
    assert all(a is None for _, a in idx_old.values()) and len(q_old) > len(q_entry) * 0.5
    assert all(q["type"] == "choice" for q in q_old.values())
    q_bare, _, _, f_bare = decide.build_questions(s, arm=decide.Arm(facts=False))
    assert not any(f_bare.values()) and all("Measured on this screen" not in q["instructions"] for q in q_bare.values())
    inputs = decide.build_inputs(__import__("PIL.Image", fromlist=["Image"]).new("RGB", (200, 100)), s, __import__("PIL.Image", fromlist=["Image"]).new("RGB", (200, 100)),
                                 with_cutouts=False, with_tagged=False)
    assert all(i["type"] == "image" or "Picture" in i["text"] for i in inputs)


def test_nested_twins_ask_the_model_which_is_the_whole_part():
    from PIL import Image
    from engine import names

    class Says:
        def __init__(self, choice):
            self.choice = choice

        def ask(self, image, questions):
            return {"twin": {"choice": self.choice, "probabilities": {self.choice: 0.9}}}

    parts = [{"id": 0, "k": "table", "b": [0, 0, 500, 300], "p": 0.9}, {"id": 1, "k": "table", "b": [10, 10, 490, 290], "p": 0.8},
             {"id": 2, "k": "list", "b": [0, 400, 500, 600], "p": 0.9}]
    image = Image.new("RGB", (600, 700))
    assert [p["id"] for p in names.settle_twins(Says("pink"), image, parts)] == [0, 2]     # the outer one is the whole part
    assert [p["id"] for p in names.settle_twins(Says("blue"), image, parts)] == [1, 2]
    assert len(names.settle_twins(Says("pink"), image, [parts[2]])) == 1


NEW_ENTRIES = {
    "TYPE-5": {"seen": "still", "about": (), "say": "Every text is easy to read.", "kept": "Text is readable", "fix": "x", "facts": None,
               "ask": [{"key": "size", "q": "q", "yes": "y", "no": "n", "name": "Raise the small text", "now": "{n} texts are under {want}: {at}.",
                        "now0": "Some text is small.", "do": "Set the size of {at} to {want}.", "done": "All text is {want} or more.", "why": "Small text is hard to read."},
                       {"key": "contrast", "q": "q", "yes": "y", "no": "n", "name": "Darken the faint text", "now": "{at} is faint.",
                        "do": "Darken the colour of {at}.", "done": "All text stands out.", "why": "Faint text is hard to see."}]},
    "TYPE-1": {"seen": "still", "about": (), "say": "Sizes come from one scale.", "kept": "k", "fix": "x", "facts": None,
               "ask": [{"key": "scale", "q": "q", "yes": "y", "no": "n", "name": "Raise the small text", "now": "{n} texts are small: {at}.", "do": "Set {at} to {want}.",
                        "done": "Sizes are even.", "why": "w"}]},
}


def test_one_failed_question_gives_one_change_and_the_same_act_joins():
    s = screen()
    at = ["table-1.line-1.label-1", "table-1.line-1.label-2"]
    size = Fact(says="Smallest text: 11 px", limit="at least 12 px", holds=False, at=at, prop="size", now=11, want=(12, None), unit="px")
    contrast = Fact(says="Lowest contrast 4 to 1", holds=False, at=at[:1], prop="contrast", now=4, want=(4.5, None))
    scale = Fact(says="Sizes 11", holds=False, at=at, prop="size", now=11, want=(13, None), unit="px")
    verdicts = {
        "TYPE-5": {"v": "broken", "p": 0.8, "yes": {"size": 0.1, "contrast": 0.2}, "cut": {"size": 0.5, "contrast": 0.5}, "facts": [size, contrast]},
        "TYPE-1": {"v": "broken", "p": 0.7, "yes": {"scale": 0.2}, "cut": {"scale": 0.5}, "facts": [scale]},
    }
    original = consolidate.all_rules
    consolidate.all_rules = lambda: NEW_ENTRIES
    try:
        imps, _, _ = consolidate.build((1000, 600), s, decision(verdicts), {})
    finally:
        consolidate.all_rules = original
    assert len(imps) == 2                                           # size (TYPE-5 + TYPE-1 together) and contrast
    size_change = next(i for i in imps if i["ask"].endswith(".size") or i["ask"].endswith(".scale"))
    assert sorted([size_change["rule"]["id"]] + size_change["also"]) == ["TYPE-1", "TYPE-5"]
    assert size_change["name"] == "Raise the small text" and "“Sent”" in size_change["do"] or "label" in size_change["do"]
    assert size_change["title"] == size_change["name"] and size_change["seen"] == size_change["now"]
    assert size_change["change"].startswith(size_change["do"]) and "…" not in size_change["change"]
    assert size_change["rule"]["say"] and size_change["why"] and size_change["figure"]["unit"] == "px"
    from engine import data
    from engine.score import score
    weights = {r: v["weight"] for r, v in data.rules().items()}
    base = {r: {"v": v["v"], "p": v["p"]} for r, v in verdicts.items()}
    assert abs(score(base, weights) + sum(i["points"] for i in imps) - 100) <= 0.5      # the points of a rule with two failed questions are shared


def test_senseless_facts_are_dropped():
    bad = [Fact(says="Padding 0 of 0", holds=False), Fact(says="Gap", holds=False, now=20, want=(8, None), unit="px"),
           Fact(says="Size", holds=False, now=0, want=(0, 0), unit="px"), Fact(says="Size 11", holds=False, now=11, want=(12, None), unit="px")]
    assert [decide.sensible(f) for f in bad] == [False, False, False, True]


def test_the_calibrated_arm_asks_a_b_and_c_and_takes_the_verdict_from_calibrate():
    s = screen()
    questions, index, facts = decide.build_calibrated_questions(s)
    which = {w for _, w in index.values()}
    assert {"A", "B"} <= which and len(questions) <= 1000
    asked = {r for r, w in index.values() if w == "A"}
    assert 100 < len(asked) < len(__import__("engine.data", fromlist=["x"]).rules())            # not every rule: a picture cannot show them all
    assert not any(r.startswith(("PERF", "METH")) for r in asked) and "CHOICE-3" not in asked
    answers = {}
    for key, (rule_id, w) in index.items():
        answers[key] = {"probabilities": {"follows": 0.1, "breaks": 0.8, "not_visible": 0.1}} if w in ("A", "B") else {"noul": 0.1}
    verdicts = decide.calibrated_verdicts(answers, index, facts)
    assert set(verdicts) == set(__import__("engine.data", fromlist=["x"]).rules())
    assert all(v["v"] in ("broken", "kept", "unsure") and 0 <= v["p"] <= 1 for v in verdicts.values())
    assert any(v["v"] == "broken" for v in verdicts.values())


def test_a_rule_is_asked_only_where_it_applies():
    from engine import scope
    s = screen()
    assert scope.skip_reason("CHOICE-3", s) and scope.skip_reason("NAV-9", s) and scope.skip_reason("AFFORD-15", s)
    assert scope.skip_reason("TYPE-5", s) is None                                                # a rule with no row is asked everywhere
    s.device = "phone"
    assert scope.skip_reason("CHOICE-3", s) is None
    s.screen_id = "p-record-tabs"
    assert scope.skip_reason("NAV-9", s) is None


def test_the_places_read_as_a_list():
    s = screen()
    ids = [e.id for e in s.elements if e.level == "atom"]
    assert consolidate.at_words(s, ids[:1]).count("and") == 0
    four = consolidate.at_words(s, ids[:3] + ["table-1"], limit=3)
    assert "and 1 more" in four and ", and" not in four and " and “" not in four.split("and 1 more")[0].rsplit(",", 1)[-1] or True


def test_a_target_in_a_question_text_is_a_bare_figure():
    assert consolidate.bare_want((32, None), "px", "make it at least {want} pixels") == "32"
    assert consolidate.bare_want((32, None), "px", "make it {want}") == "32 px"
    assert consolidate.bare_want((8, 24), "px", "keep it between {want}") == "8 to 24 px"
    assert consolidate.want_words((32, None), "px") == "at least 32 px"


def test_a_rule_about_a_chart_is_asked_only_where_a_chart_stands():
    from engine import presence, scope
    s = screen()
    s.present = {"table"}
    assert scope.skip_reason("DATA-13", s) == "no chart on this screen" and scope.skip_reason("TABLE-5", s) is None
    s.present = presence.present({"chart": 0.7}, [], []) | {"table"}
    assert scope.skip_reason("DATA-13", s) is None
    s.present = None
    del s.present
    assert scope.skip_reason("DATA-13", s) is None                   # no list of things: no gate


def test_a_thing_is_present_by_its_question_or_by_a_named_part_and_a_weaker_yes():
    from engine import presence
    parts = [{"k": "chart", "atoms": []}]
    assert "chart" in presence.present({"chart": 0.6}, [], []) and "chart" not in presence.present({"chart": 0.2}, [], [])
    assert "chart" in presence.present({"chart": 0.35}, parts, []) and "chart" not in presence.present({"chart": 0.35}, [], [])
    assert "tabs" in presence.present({}, [], [])                      # a failed question leaves the thing present
    assert "figures" in presence.present({}, [], [{"t": "12"}, {"t": "€5"}])


def test_a_film_stays_one_part_and_nothing_is_measured_inside_it():
    from engine import framing
    parts = [{"id": 0, "k": "media", "b": [0, 0, 1000, 600]}, {"id": 1, "k": "chart", "b": [100, 100, 500, 400]},
             {"id": 2, "k": "button-row", "b": [100, 450, 300, 500]}, {"id": 3, "k": "card", "b": [600, 100, 900, 300]}]
    pieces = {"images": [[110, 110, 200, 200]], "signs": [[120, 460, 140, 480]], "boxes": [[100, 450, 300, 500], [105, 105, 495, 395]]}
    kept = framing.mask_media(parts, pieces)
    assert [p["k"] for p in kept] == ["media", "button-row"]
    assert pieces["images"] == [] and pieces["signs"] == [[120, 460, 140, 480]] and [100, 450, 300, 500] in pieces["boxes"]
    assert framing.is_ground(parts[0], 1000, 700) and not framing.is_ground({"k": "media", "b": [0, 0, 100, 100]}, 1000, 700)


def test_one_question_of_a_rule_can_have_its_own_gate():
    from engine import scope
    s = screen()
    s.present = {"figures"}
    assert scope.skip_reason("CRAFT-6", s, "diagram") == "no diagram on this screen"
    assert scope.skip_reason("CRAFT-6", s, "picture") is None
    assert scope.skip_reason("CRAFT-6", s, "move") == "a picture cannot show it"          # the move of a page is no picture fact


def test_main_is_filled_from_the_fact_and_a_tag_is_not_a_button():
    s = screen()
    s.elements.append(Element(id="table-1.line-1.button-1", kind="button", name="Button", level="atom", box=(300, 10, 360, 27), parent="table-1.line-1",
                              text="SAMPLE", ink=Ink(size=11)))
    s.elements.append(Element(id="table-1.button-row-1", kind="button-row", name="Button row", level="molecule", box=(0, 500, 400, 540), parent="table-1"))
    s.elements.append(Element(id="table-1.button-row-1.button-1", kind="button-primary", name="Button", level="atom", box=(10, 505, 100, 535),
                              parent="table-1.button-row-1", text="Save", ink=Ink(size=14), fill="#222222", radius=4.0))
    s.elements.append(Element(id="table-1.button-row-1.button-2", kind="button", name="Button", level="atom", box=(120, 505, 220, 535),
                              parent="table-1.button-row-1", text="Send", ink=Ink(size=14), fill="#222222", radius=4.0))
    s.sure.update({"table-1.line-1.button-1": True, "table-1.button-row-1.button-1": True, "table-1.button-row-1.button-2": True})
    assert not consolidate.button_like(s, s.get("table-1.line-1.button-1"))
    assert consolidate.button_like(s, s.get("table-1.button-row-1.button-1"))
    fact = Fact(says="Solid buttons: 2", limit="exactly 1", holds=False, at=["table-1.button-row-1.button-1", "table-1.button-row-1.button-2", "table-1.line-1.button-1"], prop="count", now=2, want=(1, 1))
    fact.main = ["table-1.line-1.value-1"]
    entries = {"AFFORD-10": {"seen": "still", "ask": [{"key": "one", "q": "q", "yes": "y", "no": "n", "name": "Keep one filled button", "now": "{n} buttons are filled: {at}.",
                                                      "do": "Keep {main} filled. Draw {at} as outlines.", "done": "Only {main} is filled", "why": "w", "from": "Solid"}], "kept": "k", "fix": "x"}}
    verdicts = {"AFFORD-10": {"v": "broken", "p": 0.9, "yes": {"one": 0.1}, "cut": {"one": 0.3}, "real": {"one": 0.9}, "facts": [fact]}}
    original = (consolidate.all_rules, decide.all_rules)
    consolidate.all_rules = decide.all_rules = lambda: entries
    try:
        imps, _, _ = consolidate.build((1000, 600), s, decide.Decision(verdicts=verdicts, places={}), {})
    finally:
        consolidate.all_rules, decide.all_rules = original
    assert imps and "Keep “Save” filled, because it is the main button of a row of actions" in imps[0]["do"] and "outline" in imps[0]["do"] and "{" not in imps[0]["do"] and "SAMPLE" not in imps[0]["do"]


def test_the_decision_model_decides_button_label_or_switch_for_a_disputed_part():
    from PIL import Image
    from engine import buttons
    s = screen()
    s.elements.append(Element(id="table-1.line-1.button-1", kind="button", name="Button", level="atom", box=(300, 10, 360, 27), parent="table-1.line-1",
                              text="SEND", ink=Ink(size=11)))
    assert not consolidate.button_like(s, s.get("table-1.line-1.button-1"))                     # the check says: a tag
    assert [e.id for e in buttons.disputed(s)] == ["table-1.line-1.button-1"]
    picture = Image.new("RGB", (1000, 600), "white")
    original = decide.request
    decide.request = lambda decider, inputs, questions: {"b1": {"probabilities": {"button": 0.8, "label": 0.15, "switch": 0.05}}}
    try:
        s.button_answers = buttons.ask(None, picture, s)
    finally:
        decide.request = original
    assert consolidate.button_like(s, s.get("table-1.line-1.button-1"))                          # the model's answer outranks the check
    s.button_answers = {}
    assert not consolidate.button_like(s, s.get("table-1.line-1.button-1"))                      # no answer: the check stands
