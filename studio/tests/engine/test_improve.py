from PIL import Image

from engine import data, improve
from engine.score import score


class FakeDecider:
    """Answers every 'which frame' question with frame 1 and the third rule with 'the whole screen'."""
    errors = []

    def ask(self, image, questions):
        out = {}
        for n, key in enumerate(questions):
            choice = "whole" if n % 3 == 2 else "f1"
            out[key] = {"choice": choice, "probabilities": {choice: 0.9}, "confidence": 0.9}
        return out


def part(i, kind, name, box, words=()):
    return {"id": i, "k": kind, "name": name, "b": box, "atoms": [{"a": "label", "t": w, "b": box, "p": 0.9} for w in words]}


def test_every_broken_or_partly_rule_gets_an_improvement_and_back():
    image = Image.new("RGB", (1000, 800), "white")
    parts = [part(0, "top-bar", "Top bar", [0, 0, 1000, 80], ["Invoices", "Reports"]), part(1, "card", "Card", [100, 200, 500, 500], ["Total"])]
    ids = [r for r in data.rules()][:40]
    verdicts = {r: {"v": "kept", "p": 0.9} for r in ids}
    broken = ids[:3] + ids[10:13] + ids[20:22]
    for r in broken[:5]:
        verdicts[r] = {"v": "broken", "p": 0.8}
    for r in broken[5:]:
        verdicts[r] = {"v": "partly", "p": 0.55}
    counted = [{"kind": "fault", "rule": broken[0], "title": "Two cards have the same name", "seen": "Seen words", "change": "Rename them",
                "where": [[100.0, 200.0, 300.0, 260.0]], "weight": 9, "id": "x"},
               {"kind": "good", "rule": ids[30], "title": "Clear leader", "seen": "It is big", "change": "", "where": [[0.0, 0.0, 50.0, 20.0]], "weight": 3, "id": "y"}]
    flagged = [r for r, v in verdicts.items() if v["v"] in ("broken", "partly")]
    places = improve.find_places(FakeDecider(), image, flagged, parts)
    items = improve.plan(image, parts, counted, verdicts, places)
    strengths = improve.counted_strengths(counted, 1000, 800)
    improvements, good = improve.finish(image, parts, items, counted, verdicts, strengths)
    named = {r for i in improvements for r in i["rules"]}
    assert named == set(broken)                                              # both directions
    assert all(v.get("improvement") for r, v in verdicts.items() if v["v"] != "kept")
    assert improvements[0]["from"] == "measured" and improvements[0]["title"] == "Two cards have the same name"
    assert [i["rank"] for i in improvements] == list(range(1, len(improvements) + 1))
    assert all(i["rules"] and i["where"] and i["gain"] and i["change"] for i in improvements)
    assert good and good[0]["title"] == "Clear leader"
    judged = [i for i in improvements if i["from"] == "judged"]
    assert any(i["frames"] == [] for i in judged)                            # a whole-screen fault names no frame
    assert score({r: {"v": v["v"], "p": v["p"]} for r, v in verdicts.items()}, {r: 2 for r in verdicts}) is not None


def test_a_set_of_frames_names_the_frames_inside_it():
    parts = [part(0, "card", "Card", [100, 100, 200, 200]), part(1, "card", "Card", [300, 100, 400, 200])]
    assert improve.holding_frames([[90, 90, 410, 210]], parts) == [0, 1]          # the centre lies between the cards
    assert improve.holding_frames([[110, 120, 130, 140]], parts) == [0]            # the smallest frame that holds it


def test_without_a_writing_model_no_text_holds_rule_text():
    image = Image.new("RGB", (1000, 800), "white")
    parts = [part(0, "top-bar", "Top bar", [0, 0, 1000, 80], ["Invoices", "Reports"])]
    ids = list(data.rules())[:12]
    verdicts = {r: {"v": "broken", "p": 0.8} for r in ids}
    items = improve.plan(image, parts, [], verdicts, {r: 0 for r in ids})
    improvements, _ = improve.finish(image, parts, items, [], verdicts)
    for item in improvements:
        text = " ".join([item["title"], item["seen"], item["change"], item["gain"]])
        assert len(item["title"]) <= improve.TITLE_LIMIT
        for rule_id in item["rules"]:
            rule = data.rules()[rule_id]
            assert rule["rule"][:40] not in text and rule["right"][:40] not in text and rule["title"] not in text
        assert "Decision 2" not in text
    assert any("Invoices" in i["seen"] or "Invoices" in i["change"] for i in improvements)


def test_a_remark_that_is_not_true_drops_its_improvement_and_its_rules_go_unsure():
    from engine import writer

    class Truth:
        def ask(self, image, questions):
            return {k: {"noul": 0.9 if k in ("r0", "r2", "r4") else 0.1} for k in questions}

    items = [{"from": "written", "seen": "true one", "rules": ["A"]}, {"from": "written", "seen": "false one", "rules": ["B"]}]
    candidates = [{"rule": "X", "frame": 1, "seen": "a true candidate", "change": "c", "title": "t"},
                  {"rule": "Y", "frame": 2, "seen": "a false candidate", "change": "c", "title": "t"}]
    strengths = [{"rule": "S", "seen": "a true strength", "frame": 0}, {"rule": "T", "seen": "a false strength", "frame": 0}]
    confirmed, untrue, kept = writer.verify(Truth(), None, items, candidates, strengths)
    assert [i["seen"] for i in untrue] == ["false one"]
    assert [c["rule"] for c in confirmed] == ["X"]
    assert [x["rule"] for x in kept] == ["S"]
