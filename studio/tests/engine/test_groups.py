from engine import groups
from engine.tagged import Element, Screen


def screen():
    s = Screen(width=1000, height=800, unit=1.0)
    s.elements = [Element(id="conversation-1", kind="conversation", name="Conversation", level="organism", box=(0, 0, 600, 500))]
    for i in range(4):
        s.elements.append(Element(id="conversation-1.message-%d" % (i + 1), kind="message", name="Message", level="molecule",
                                  box=(10, 10 + 100 * i, 590, 100 + 100 * i), parent="conversation-1", like="conversation-1.message"))
        s.elements.append(Element(id="conversation-1.message-%d.body-1" % (i + 1), kind="body", name="Body", level="atom",
                                  box=(20, 20 + 100 * i, 500, 40 + 100 * i), parent="conversation-1.message-%d" % (i + 1), text="Hello"))
    s.elements.append(Element(id="top-bar-1", kind="top-bar", name="Top bar", level="organism", box=(0, 700, 1000, 760)))
    return s


def test_a_group_has_its_kinds_with_an_example_and_a_count():
    g = groups.groups(screen())
    assert [x["element"] for x in g] == ["conversation-1"]                       # a top bar is no group
    kinds = g[0]["kinds"]
    assert len(kinds) == 1 and kinds[0]["kind"] == "message" and kinds[0]["count"] == 4
    assert kinds[0]["example"] == "conversation-1.message-1" and kinds[0]["id"] == "group-1.kind-1"


def test_where_the_offenders_stand_among_the_kinds():
    s = screen()
    g = groups.groups(s)
    group, kind, affected = groups.locate(g, ["conversation-1.message-1.body-1", "conversation-1.message-3.body-1", "top-bar-1"])
    assert group["id"] == "group-1" and kind["kind"] == "message" and affected == 2
    assert groups.locate(g, ["top-bar-1"]) == (None, None, 0)


def test_the_questions_number_the_kinds():
    g = groups.groups(screen())[0]
    q = groups.name_questions(g)
    assert set(q) == {"group", "kind1"} and "none" in q["group"]["criteria"] and "numbered 1" in q["kind1"]["instructions"]


def test_the_names_come_from_the_model_and_a_failed_call_keeps_today_names():
    s = screen()
    from PIL import Image
    g = groups.groups(s)

    class Says:
        pass

    picture = Image.new("RGB", (1000, 800), "white")
    original = groups.name_group
    groups.name_group = lambda decider, picture, screen, group: {}                  # the call failed
    try:
        assert groups.names(Says(), picture, s, g)[0]["name"] == "Conversation"
    finally:
        groups.name_group = original
    answers = {"group": {"probabilities": {"conversation": 0.9, "none": 0.1}}, "kind1": {"probabilities": {"post": 0.7, "message": 0.2, "none": 0.1}}}
    original = groups.name_group
    groups.name_group = lambda decider, picture, screen, group: answers
    try:
        named = groups.names(Says(), picture, s, groups.groups(s))
    finally:
        groups.name_group = original
    assert named[0]["kinds"][0]["kind"] == "post" and named[0]["kinds"][0]["p"] == 0.7


def test_groups_from_the_geometry_of_rows_become_element_names_and_the_contract_shape():
    s = screen()
    s.element_of = {10: "conversation-1.message-1", 11: "conversation-1.message-2", 12: "conversation-1.message-3", 13: "conversation-1.message-4"}
    raw = [{"id": "g", "box": [0, 0, 600, 500], "items": [10, 11, 12, 13], "axis": "down", "pitch": 100, "columns": None,
            "kinds": [{"id": "g.k", "items": [10, 11, 12], "example": 10, "differs": "the usual one"},
                      {"id": "g.k2", "items": [13], "example": 13, "differs": "own ground"}]}]
    g = groups.from_rows(raw, s)
    assert len(g) == 1 and [k["count"] for k in g[0]["kinds"]] == [3, 1] and g[0]["kinds"][1]["differs"] == "own ground"
    shown = groups.as_shares(g, s)[0]
    assert shown["type"] == "message" and shown["count"] == 4 and len(shown["kinds"][0]["items"]) == 3
    assert shown["kinds"][0]["example"]["id"] == "conversation-1.message-1" and len(shown["kinds"][0]["example"]["box"]) == 4
    assert "own ground" in groups.name_questions(g[0])["kind2"]["instructions"]
    assert groups.from_rows([], s) == [] and groups.from_rows(None, s) == []


def test_no_two_kinds_of_a_group_share_a_name_and_a_group_needs_repeated_items():
    g = {"id": "g", "kinds": [{"name": "List item", "differs": "the usual one", "count": 5}, {"name": "List item", "differs": "own ground", "count": 1},
                              {"name": "List item", "differs": "dimmer text", "count": 1}], "p": 0.8, "count": 7}
    answers = {"role1": {"probabilities": {"usual": 0.9, "header": 0.1}}, "role2": {"probabilities": {"usual": 0.6, "selected": 0.3, "problem": 0.1}},
               "role3": {"probabilities": {"usual": 0.5, "selected": 0.45, "header": 0.05}}}
    groups.assign_roles(g, answers)
    names = [k["name"] for k in g["kinds"]]
    assert names == ["Usual item", "Item with a problem", "Selected item"] and len(set(names)) == 3
    assert groups.repeated(g)
    assert not groups.repeated({"p": 0.39, "kinds": [{"count": 1}], "count": 6 - 6 + 2})
    assert not groups.repeated({"p": 0.9, "kinds": [{"count": 1}, {"count": 1}], "count": 2})
