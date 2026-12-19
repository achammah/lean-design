from engine.judge import apply_counted, classify


def test_thresholds():
    assert classify({"follows": 0.1, "breaks": 0.85, "not_visible": 0.05})[0] == "broken"
    assert classify({"follows": 0.8, "breaks": 0.15, "not_visible": 0.05})[0] == "kept"
    assert classify({"follows": 0.4, "breaks": 0.5, "not_visible": 0.1})[0] == "partly"
    assert classify({"follows": 0.1, "breaks": 0.1, "not_visible": 0.8}) == ("not_visible", 0.8)
    assert classify({"follows": 0.3, "breaks": 0.2, "not_visible": 0.5})[0] == "unsure"


def test_the_probability_of_the_verdict():
    assert classify({"follows": 0.1, "breaks": 0.85, "not_visible": 0.05})[1] == 0.85
    assert classify({"follows": 0.8, "breaks": 0.15, "not_visible": 0.05})[1] == 0.8


def test_counted_faults_outrank_the_model():
    verdicts = {"TYPE-1": ("kept", 0.9, {}), "COLOR-6": ("broken", 0.8, {})}
    counted = [{"kind": "fault", "rule": "TYPE-1"}, {"kind": "good", "rule": "COLOR-6"}]
    result = apply_counted(verdicts, counted)
    assert result["TYPE-1"][0] == "broken" and result["COLOR-6"][0] == "kept"
