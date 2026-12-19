"""GET /api/assessments/{id}/attest: the figures of the block "Attested" on the reading page."""
import pytest

from conftest import png_bytes


@pytest.fixture
def aid(client):
    return client.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}).json()["id"]


def test_the_counts_are_the_tally_of_the_reading(client, aid):
    a = client.get(f"/api/assessments/{aid}").json()
    r = client.get(f"/api/assessments/{aid}/attest")
    assert r.status_code == 200, r.text
    got = r.json()
    t = a["tally"]
    assert got["id"] == aid
    for k, v in t.items():
        assert got["checked"][k] == v
    assert got["checked"]["judged"] == sum(v for k, v in t.items() if k != "not_visible")


def test_a_reading_with_no_tally_has_no_counts(client, aid, monkeypatch):
    from server import service
    a = client.get(f"/api/assessments/{aid}").json()
    a.pop("tally")
    monkeypatch.setattr(service, "get_assessment", lambda _id: a)
    got = client.get(f"/api/assessments/{aid}/attest").json()
    assert "checked" not in got and got["rule_set"]["count"] > 0


def test_rule_set_count_is_the_rules_the_tool_lists_and_engine_has_a_version(client, aid):
    n = len(client.get("/api/rules").json()["rules"])
    got = client.get(f"/api/assessments/{aid}/attest").json()
    assert got["rule_set"]["count"] == n
    assert got["engine"]["version"] == client.get("/api/health").json()["version"]


def test_with_the_stand_in_rules_nothing_is_called_proved(client, aid):
    got = client.get(f"/api/assessments/{aid}/attest").json()
    assert got["rule_set"]["proved"] is False


def test_proved_only_when_the_library_is_built_and_its_count_matches(client, aid, tmp_path, monkeypatch):
    from server import attest, ports, service
    lean = tmp_path / "lean"
    (lean / "DesignRules").mkdir(parents=True)
    (lean / ".lake" / "build").mkdir(parents=True)
    (lean / "lean-toolchain").write_text("leanprover/lean4:v4.35.0\n")
    n = len(service.rules_list())
    chk = lean / "DesignRules" / "Checks.lean"
    monkeypatch.setattr(attest, "_lean_dir", lambda: lean)
    monkeypatch.setattr(ports, "status", lambda: {"engine": "real", "rules": "real"})
    monkeypatch.setattr(service, "lean_available", lambda: True)
    chk.write_text(f"theorem rule_count : allRules.length = {n} := by decide +kernel\n")
    got = client.get(f"/api/assessments/{aid}/attest").json()["rule_set"]
    assert got["proved"] is True and got["lean"] == "4.35.0"
    chk.write_text(f"theorem rule_count : allRules.length = {n + 1} := by decide +kernel\n")
    assert client.get(f"/api/assessments/{aid}/attest").json()["rule_set"]["proved"] is False
    chk.write_text(f"theorem rule_count : allRules.length = {n} := by decide +kernel\n")
    (lean / ".lake" / "build").rmdir()
    assert client.get(f"/api/assessments/{aid}/attest").json()["rule_set"]["proved"] is False
    monkeypatch.setattr(service, "lean_available", lambda: False)
    (lean / ".lake" / "build").mkdir()
    assert client.get(f"/api/assessments/{aid}/attest").json()["rule_set"]["proved"] is False


def test_taste_is_the_studios_until_a_person_uses_their_own(client, aid, monkeypatch):
    from server import taste
    t = client.get(f"/api/assessments/{aid}/attest").json()["taste"]
    st = client.get("/api/tune/state").json()
    assert t["whose"] == "studio" and t["picks"] == st["house"]["picks"]
    monkeypatch.setattr(taste, "person_for", lambda request: "a" * 64)
    monkeypatch.setattr(taste, "uses", lambda pid: True)
    monkeypatch.setattr(taste, "person_profile", lambda pid: {"agreement": {"mine": 0.8125, "n": 16}})
    monkeypatch.setattr(taste, "person_picks", lambda pid: [{"a": "x", "b": "y", "winner": "x"}] * 3)
    monkeypatch.setattr(taste, "_decided", lambda P: P)
    t = client.get(f"/api/assessments/{aid}/attest").json()["taste"]
    assert t == {"whose": "yours", "picks": 3, "predicts": 0.812} or t == {"whose": "yours", "picks": 3, "predicts": 0.813}


def test_a_figure_the_tool_does_not_hold_is_left_out(client, aid, monkeypatch):
    from server import taste
    monkeypatch.setattr(taste, "house_state", lambda: {"picks": 0, "usable": None, "agreement": {"mine": None, "prior": None, "n": 0}})
    t = client.get(f"/api/assessments/{aid}/attest").json()["taste"]
    assert t == {"whose": "studio", "picks": 0}


def test_no_cookie_is_made_by_the_route(client, aid):
    r = client.get(f"/api/assessments/{aid}/attest")
    assert "set-cookie" not in r.headers


def test_an_unknown_reading_is_a_404(client):
    assert client.get("/api/assessments/0101-000000-0000/attest").status_code == 404


def test_a_visitor_reads_only_their_own(make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", "operator-secret-for-tests")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    from server import public
    public.reset_limits()
    a, b = make_client(), make_client()
    a.headers.update({"x-forwarded-for": "10.0.0.1"})
    b.headers.update({"x-forwarded-for": "10.0.0.2"})
    aid = a.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}).json()["id"]
    assert a.get(f"/api/assessments/{aid}/attest").status_code == 200
    assert b.get(f"/api/assessments/{aid}/attest").status_code == 404
    public.reset_limits()


# ---------------------------------------------------------------- the proof receipt (a machine with Lean wrote it; the hosted copy has none)
def _lean_tree(tmp_path, n, write=True, count=None):
    import json
    from server import attest
    lean = tmp_path / "lean2"
    (lean / "DesignRules" / "Lib").mkdir(parents=True)
    (lean / "DesignRules" / "Checks.lean").write_text(f"theorem rule_count : allRules.length = {n} := by decide +kernel\n")
    (lean / "DesignRules" / "Lib" / "A.lean").write_text("def A : Rule := {}\n")
    (lean / "DesignRules.lean").write_text("import DesignRules.All\n")
    (lean / "lean-toolchain").write_text("leanprover/lean4:v4.35.0\n")
    if write:
        (lean / "proof-receipt.json").write_text(json.dumps({"rules": n if count is None else count, "lean": "4.35.0", "day": "2026-12-18", "sha256": attest.sources_hash(lean)}))
    return lean


@pytest.fixture
def no_live_lean(monkeypatch):
    from server import ports, service
    monkeypatch.setattr(ports, "status", lambda: {"engine": "real", "rules": "real"})
    monkeypatch.setattr(service, "lean_available", lambda: False)


def _rule_set(client, aid, lean, monkeypatch):
    from server import attest
    monkeypatch.setattr(attest, "_lean_dir", lambda: lean)
    return client.get(f"/api/assessments/{aid}/attest").json()["rule_set"]


def test_a_matching_receipt_gives_the_proof_words_with_its_day(client, aid, tmp_path, monkeypatch, no_live_lean):
    from server import service
    lean = _lean_tree(tmp_path, len(service.rules_list()))
    got = _rule_set(client, aid, lean, monkeypatch)
    assert got["proved"] is True and got["day"] == "2026-12-18" and got["count"] == len(service.rules_list())


def test_a_changed_rule_file_gives_no_proof_words(client, aid, tmp_path, monkeypatch, no_live_lean):
    from server import service
    lean = _lean_tree(tmp_path, len(service.rules_list()))
    (lean / "DesignRules" / "Lib" / "A.lean").write_text("def A : Rule := { id := 1 }\n")
    got = _rule_set(client, aid, lean, monkeypatch)
    assert got["proved"] is False and "day" not in got


def test_no_receipt_gives_no_proof_words(client, aid, tmp_path, monkeypatch, no_live_lean):
    from server import service
    lean = _lean_tree(tmp_path, len(service.rules_list()), write=False)
    got = _rule_set(client, aid, lean, monkeypatch)
    assert got["proved"] is False and "day" not in got


def test_a_receipt_with_another_count_gives_no_proof_words(client, aid, tmp_path, monkeypatch, no_live_lean):
    from server import service
    n = len(service.rules_list())
    lean = _lean_tree(tmp_path, n, count=n + 1)
    got = _rule_set(client, aid, lean, monkeypatch)
    assert got["proved"] is False and "day" not in got


def test_a_broken_receipt_file_gives_no_proof_words(client, aid, tmp_path, monkeypatch, no_live_lean):
    from server import service
    lean = _lean_tree(tmp_path, len(service.rules_list()), write=False)
    (lean / "proof-receipt.json").write_text("{not json")
    assert _rule_set(client, aid, lean, monkeypatch)["proved"] is False


def test_the_hash_does_not_hold_the_folder_name_and_ignores_the_build(tmp_path):
    from server import attest
    a, b = _lean_tree(tmp_path, 3, write=False), None
    h = attest.sources_hash(a)
    (a / ".lake" / "build").mkdir(parents=True)
    (a / ".lake" / "build" / "X.lean").write_text("junk")
    assert attest.sources_hash(a) == h and len(h) == 64


def test_the_sentence_of_a_cut_page_comes_from_the_record_only_when_there(client, aid, monkeypatch):
    from server import service
    a = client.get(f"/api/assessments/{aid}").json()
    assert "page_cut" not in client.get(f"/api/assessments/{aid}/attest").json()
    a["page_cut"] = "The page is cut after 8 screens."
    monkeypatch.setattr(service, "get_assessment", lambda _id: a)
    assert client.get(f"/api/assessments/{aid}/attest").json()["page_cut"] == "The page is cut after 8 screens."
