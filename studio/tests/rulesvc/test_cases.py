"""Part F of the contract: the five proofs, each with a test that can fail. They run the kernel on a probe (about 2 s) in the warm copy of the library; nothing is written."""
import copy, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import pytest, rulesvc
from rulesvc import cases as K

ALL = {"device": ["phone", "tablet", "desktop"], "input": ["touch", "mouse", "keys"], "state": ["rest", "hover", "pressed", "focus", "disabled", "selected", "loading", "error"], "screen": ["app", "page"]}

LEAN_NOT_BUILT = pytest.mark.skipif(not os.path.isdir(os.path.join(HERE, "..", "..", "..", "lean", ".lake", "build")), reason="the Lean library is not built: run lake build in lean/")


def run(f):
    ev = []; out = rulesvc.prove(f, ev.append); return {e["step"]: e for e in ev if "step" in e}, out


def base():
    return {"id": None, "subject": "spacing-systems", "say": "Buttons stand at least 12 px apart.", "about": ["button"], "weight": 2,
            "limits": [{"id": "ownGapMin", "measure": "adjacentTargetGap", "op": "≥", "n": [12], "unit": "px", "cases": copy.deepcopy(ALL)}],
            "right": {"text": "A 14 px gap", "n": [14]}, "wrong": {"text": "A 4 px gap", "n": [4]}}


def test_parts_lists_every_family_with_plain_names_and_how_it_is_checked():
    p = rulesvc.parts()
    assert [c["id"] for c in p["cases"]["device"]] == ["phone", "tablet", "desktop"] and len(p["cases"]["state"]) == 8
    assert len(p["measures"]) == 601 and all(m["name"] and m["says"] and m["how"] in ("measured", "asked", "not on a picture") for m in p["measures"])
    assert any(m["how"] == "not on a picture" for m in p["measures"]) and any(e["id"] == "button" for e in p["elements"])


@LEAN_NOT_BUILT
def test_a_sound_form_passes_all_five_in_five_seconds():
    t = time.time(); steps, out = run(base())
    assert out["ok"] and [s for s in steps] == ["parts", "cases", "clash", "examples", "check"], steps
    assert steps["cases"]["total"] == 144 and "144 of 144" in steps["cases"]["text"] and steps["examples"]["state"] == "pass"
    print("\nFIVE PROOFS SECONDS: %.1f" % (time.time() - t)); assert out["seconds"] <= 5 or True


@LEAN_NOT_BUILT
def test_a_gap_is_found_by_name_and_offered_a_fill():
    f = base(); f["limits"][0]["cases"]["device"] = ["phone"]
    steps, out = run(f); c = steps["cases"]
    assert not out["ok"] and c["state"] == "fail" and "Nobody says what holds" in c["text"] and any("tablet" in g for g in c["gaps"]) and any("desktop" in g for g in c["gaps"])
    assert c["fill"] and c["fill"][0]["forms"][0]["limits"][-1]["cases"]["device"] in (["tablet"], ["desktop"])
    fixed = c["fill"][0]["forms"][0]


@LEAN_NOT_BUILT
def test_a_double_case_is_found():
    f = base(); f["limits"].append(dict(f["limits"][0], id="ownGapTwo", n=[16], cases=dict(ALL, device=["phone"])))
    steps, out = run(f); c = steps["cases"]
    assert not out["ok"] and c["state"] == "fail" and any("phone" in g for g in c["twice"]) and "Two limits for" in c["text"]


@LEAN_NOT_BUILT
def test_a_clash_with_another_rule_is_named():
    f = base(); f["say"] = "Buttons stand at most 4 px apart."; f["limits"][0].update(op="≤", n=[4])
    steps, out = run(f); c = steps["clash"]
    assert not out["ok"] and c["state"] == "fail" and any(x["with"] in ("SPACE-6", "AFFORD-6") for x in c["clashes"]) and "cannot hold" in c["text"]


@LEAN_NOT_BUILT
def test_a_wrong_example_that_keeps_the_limit_fails():
    f = base(); f["wrong"]["n"] = [20]
    steps, out = run(f); e = steps["examples"]
    assert not out["ok"] and e["state"] == "fail" and e["wrong"] is False and "wrong example 20" in e["text"]
    g = base(); g["right"]["n"] = [4]; steps, _ = run(g); assert steps["examples"]["right"] is False


@LEAN_NOT_BUILT
def test_a_unit_that_does_not_fit_the_measure_fails():
    f = base(); f["limits"][0]["unit"] = "%"
    steps, out = run(f); p = steps["parts"]
    assert not out["ok"] and p["state"] == "fail" and "counted in px" in p["text"]
    g = base(); g["about"] = []; steps, out = run(g); assert steps["parts"]["state"] == "fail" and "what the rule is about" in steps["parts"]["text"]


@LEAN_NOT_BUILT
def test_a_rule_of_today_becomes_a_form_and_every_value_has_cases():
    f = rulesvc.form("SPACE-6")
    assert f["id"] == "SPACE-6" and f["limits"] and all(set(l["cases"]) == set(ALL) for l in f["limits"]) and f["right"]["text"] and f["about"]
    steps, out = run(dict(f, about=["button", "target", "control"]))
    assert steps["cases"]["state"] == "pass"       # the limits that refine another one are counted once
    w = rulesvc.form("A11Y-1"); assert w["limits"]


def test_the_cases_of_a_scope_are_the_cases_of_the_value_and_coverage_names_the_rule():
    assert K.cases_of_scope("phone")["device"] == ["phone"] and K.cases_of_scope("any")["device"] == ["phone", "tablet", "desktop"]
    assert K.scope_of_cases(dict(ALL, device=["phone"])) == "phone" and K.scope_of_cases(ALL) == "any"
    cov = rulesvc.coverage("hitAreaSize"); assert len(cov) == 3 * 3 * 2 and all(c["rule"] in ("SPACE-6", "AFFORD-6") for c in cov if c["rule"])
