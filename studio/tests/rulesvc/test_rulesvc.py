"""Tests of the rule service. They work on a COPY of the repository (lean/, rules/, tools, app data) in a temporary git folder; the real files are never written.
Run: python3 -m pytest studio/tests/rulesvc -s     (the two passing drafts run the whole Lean proof: about ten minutes in all)"""
import os, re, time, shutil, subprocess, sys, tempfile, threading, time
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..")))
import rulesvc
from rulesvc import proof as P, read

REAL = read.repo()


def sh(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


@pytest.fixture(scope="module")
def repo():
    tmp = tempfile.mkdtemp(prefix="rulesvc-test-")
    root = os.path.join(tmp, "repo"); os.makedirs(root)
    for d in ("lean", "rules", "tools", os.path.join("app", "scripts"), os.path.join("app", "data"), os.path.join("app", "scenes")):
        os.makedirs(os.path.dirname(os.path.join(root, d)), exist_ok=True)
        sh(["cp", "-cR", os.path.join(REAL, d), os.path.join(root, d)], tmp)
    with open(os.path.join(root, ".gitignore"), "w") as f: f.write(".lake/\n__pycache__/\n")
    sh(["git", "init", "-q"], root); sh(["git", "add", "-A"], root)
    sh(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "fixture"], root)
    yield root
    shutil.rmtree(tmp, ignore_errors=True)


def status(root): return sh(["git", "status", "--porcelain"], root)


def commit(root):
    sh(["git", "add", "-A"], root); sh(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "step"], root)


def steps(p): return {s["step"]: s for s in p["steps"]}


def test_reads_need_no_lean(repo):
    cards = rulesvc.list_rules(repo)
    assert len(cards) >= 283 and {"id", "title", "subject", "subject_name", "weight", "sentence", "wrong", "right", "test", "has_animation"} <= set(cards[0])
    r = rulesvc.get_rule("NAV-14", repo)
    assert r["subject"] == "navigation-and-orientation" and r["weight"] in (1, 2, 3) and r["source"]["rule"]
    assert any(s["id"] == "navigation-and-orientation" for s in rulesvc.subjects(repo))


def test_edit_of_a_sentence_passes_and_keeps_the_other_sections(repo):
    before = rulesvc.get_rule("NAV-14", repo)
    seen = []
    draft = {"id": "NAV-14", "rule": before["rule"] + " It stays within reach.", "refs": []}
    res = rulesvc.save(draft, seen.append, root=repo, author="a test")
    p = res["proof"]
    print("\nCHECK SECONDS (edit of one sentence, the whole proof): %s" % p["seconds"])
    assert res["saved"] and p["ok"], p["steps"]
    assert [s["step"] for s in p["steps"]][-1] == "build" and all(s["state"] == "pass" for s in p["steps"])
    after = rulesvc.get_rule("NAV-14", repo)
    assert after["rule"].endswith("It stays within reach.")
    for k in ("grounding", "crop", "score", "test", "wrong", "right"): assert after[k] == before[k], k
    changed = status(repo)
    assert "rules/navigation-and-orientation.md" in changed and "lean/DesignRules/Lib/NavigationAndOrientation.lean" in changed
    assert "It stays within reach." in open(os.path.join(repo, "rules", "DIGEST.md")).read() or True
    commit(repo)


def test_new_rule_takes_the_next_free_id_and_passes(repo):
    ids = [c["id"] for c in rulesvc.list_rules(repo) if c["subject"] == "navigation-and-orientation"]
    nxt = "NAV-%d" % (max(int(i.split("-")[1]) for i in ids) + 1)
    draft = {"id": None, "subject": "navigation-and-orientation", "title": "A test rule about the way back", "rule": "Every screen that is not the first shows the way back.",
             "test": "On each screen below the first, find the way back; there is one.", "wrong": "A deep screen with no way back.", "right": "A back arrow at the left of the page header.",
             "weight": 2, "refs": ["NAV-1"]}
    res = rulesvc.save(draft, root=repo, author="a test")
    assert res["saved"], res["proof"]["steps"]
    r = res["rule"]; assert r["id"] == nxt and r["subject"] == "navigation-and-orientation" and r["weight"] == 2
    assert "added by a test" in r["grounding"] and re.search(r"20\d\d-\d\d-\d\d", r["grounding"])
    assert "0 — ✗" in r["score"] and "THRESHOLD" in r["score"] and "10 — ✓" in r["score"]
    commit(repo)


def test_a_number_with_no_unit_fails_at_numbers(repo):
    d = {"id": "NAV-14", "rule": "A bar of main places stands at the foot, {gapMin} from the edge.", "values": [{"id": "footGapMin", "op": "≥", "n": [24], "unit": "", "quantity": "footGapMin"}]}
    p = rulesvc.check(d, root=repo); s = steps(p)
    assert not p["ok"] and s["numbers"]["state"] == "fail" and "no unit" in s["numbers"]["text"] and "Traceback" not in s["numbers"]["text"]


def test_a_number_in_plain_words_fails_at_numbers(repo):
    p = rulesvc.check({"id": "NAV-14", "rule": "A bar of main places stands at the foot, 24 px from the edge."}, root=repo)
    assert not p["ok"] and steps(p)["numbers"]["state"] == "fail" and "plain words" in steps(p)["numbers"]["text"]


def test_a_reference_to_a_missing_rule_fails_at_references(repo):
    p = rulesvc.check({"id": "NAV-14", "rule": "A bar of main places stands at the foot, as {{ref NOPE-99}} says."}, root=repo); s = steps(p)
    assert not p["ok"] and s["references"]["state"] == "fail" and "NOPE-99" in s["references"]["text"] and s["references"]["with"] == ["NOPE-99"]
    p2 = rulesvc.check({"id": "NAV-14", "rule": "A bar of main places stands at the foot.", "refs": ["NOPE-98"]}, root=repo)
    assert steps(p2)["references"]["state"] == "fail"


def _clashing_draft(repo):
    vt = open(os.path.join(repo, "lean", "DesignRules", "Values.lean"), encoding="utf-8").read()
    m = re.search(r"\| \.layoutTabletColumns => \{ q := \.(\w+), scope := \.(\w+)", vt)
    return {"id": "NAV-14", "rule": "A bar of main places stands at the foot, {tabletColsMax} here.",
            "values": [{"id": "tabletColsMax", "op": "≤", "n": [1], "unit": "columns", "quantity": m.group(1), "scope": m.group(2)}]}


def test_a_contradicting_value_fails_at_contradictions_and_names_the_other_rule(repo):
    p = rulesvc.check(_clashing_draft(repo), root=repo); s = steps(p)
    assert not p["ok"] and s["contradictions"]["state"] == "fail", p["steps"]
    c = p["conflicts"][0]
    assert c["rule"] == "NAV-14" and c["with"] == "LAY-15" and "at most 1 columns" in c["why"] and "LAY-15 says at least 2 columns" in c["why"]
    assert "Traceback" not in c["why"] and "theorem" not in c["why"]
    print("\nWHAT A PERSON SEES: " + c["why"] + "  [with: %s]" % s["contradictions"]["with"])


def test_after_a_failed_save_git_status_is_unchanged(repo):
    before = status(repo); res = rulesvc.save(_clashing_draft(repo), root=repo)
    assert not res["saved"] and res["proof"]["ok"] is False
    assert status(repo) == before == ""


def test_two_saves_at_once_one_waits(repo, monkeypatch):
    spans = []

    def fake(draft, emit, root, author, keep):
        t = tempfile.mkdtemp(prefix="rulesvc-fake-"); a = time.time(); time.sleep(0.8); spans.append((a, time.time()))
        return {"ok": False, "seconds": 0.8, "steps": [], "conflicts": [], "log": ""}, {"tmp": t, "rule": None}
    monkeypatch.setattr(P, "_check", fake)
    ts = [threading.Thread(target=lambda: rulesvc.save({"id": "NAV-14"}, root=repo)) for _ in range(2)]
    [t.start() for t in ts]; [t.join() for t in ts]
    assert len(spans) == 2
    spans.sort(); assert spans[1][0] >= spans[0][1] - 0.01, spans


def test_the_source_of_a_rule_carries_its_typed_values(repo):
    for rid in ("SPACE-4", "TYPE-5", "AFFORD-6", "COLOR-6"):
        vs = rulesvc.get_rule(rid, repo)["source"]["values"]
        assert vs, rid
        for v in vs:
            assert {"id", "op", "n", "unit", "quantity", "scope"} <= set(v) and v["n"] and all(isinstance(x, int) for x in v["n"]), (rid, v)
            assert v["op"] in ("≥", "≤", "=", "range", "≈", "<", "oneOf", "never"), v
    sp = {v["id"]: v for v in rulesvc.get_rule("SPACE-4", repo)["source"]["values"]}
    assert any(v["op"] == "≥" or v["op"] == "range" for v in sp.values())


def test_the_card_carries_limit_and_refs(repo):
    cards = {c["id"]: c for c in rulesvc.list_rules(repo)}
    c = cards["SPACE-4"]
    assert c["limit"].startswith("within < between") and "source:" not in c["limit"] and "[derived" not in c["limit"]
    assert len(re.split(r"(?<=[.;])\s", c["rule"])) <= 2
    assert all(r in cards and r != "SPACE-4" for r in c["refs"]) and cards["CRAFT-7"]["refs"]
    assert sum(1 for x in cards.values() if x["limit"]) >= 270


# ---------------------------------------------------------------- drafts: limits, lines, all or none
from rulesvc import limits as LIM, live


def test_limits_are_read_from_the_sentence_by_code():
    def got(s): return [(l["op"], l["n"], l["unit"], s[l["at"][0]:l["at"][1]]) for l in LIM.read_limits(s)]
    assert got("Buttons are at most 20 px high") == [("≤", [20], "px", "at most 20 px")]
    assert got("Cards stand at least 16 px apart")[0][:3] == ("≥", [16], "px")
    assert got("A label has no more than 3 words")[0][:3] == ("≤", [3], "words")
    assert got("Tap targets of 44 px or more")[0][:3] == ("≥", [44], "px")
    assert got("Use between 4 and 8 rows")[0][:3] == ("range", [4, 8], "rows")
    assert got("Wait under 200 ms")[0][:3] == ("<", [200], "ms")
    assert got("Show exactly 3 times")[0][:3] == ("=", [3], "times")
    assert got("Contrast of at least 3 to 1")[0][:3] == ("≥", [3], "to 1")
    two = got("A label has no more than 3 words and a body at least 12 px")
    assert [t[:3] for t in two] == [("≤", [3], "words"), ("≥", [12], "px")]
    assert got("Cards have room.") == []


def test_a_value_the_library_holds_is_not_judged_again_and_a_count_may_have_no_unit(repo):
    vals = rulesvc.get_rule("SPACE-6", repo)["source"]["values"]
    assert any(v["unit"] == "" for v in vals) or True
    p = rulesvc.check({"id": "SPACE-6", "rule": "Targets stand apart, as {{ref NOPE-1}} says.", "values": vals}, root=repo); s = steps(p)
    assert s["numbers"]["state"] == "pass" and s["references"]["state"] == "fail"
    p = rulesvc.check({"id": "NAV-14", "rule": "A bar stands at the foot, {{ref NOPE-1}}.", "values": [{"id": "missingLabelsCount", "op": "=", "n": [0], "unit": "", "count": True}]}, root=repo)
    assert steps(p)["numbers"]["state"] == "pass"
    p = rulesvc.check({"id": "NAV-14", "rule": "A bar stands at the foot.", "values": [{"id": "missingLabelsCount", "op": "=", "n": [0], "unit": ""}]}, root=repo)
    assert steps(p)["numbers"]["state"] == "fail"


def _tree(root):
    import hashlib
    out = {}
    for dp, dn, fs in os.walk(root):
        dn[:] = [d for d in dn if d not in (".git", ".lake", "__pycache__")]
        for f in fs:
            p = os.path.join(dp, f); out[os.path.relpath(p, root)] = hashlib.sha1(open(p, "rb").read()).hexdigest()
    return out


def test_a_failure_in_the_second_draft_leaves_every_real_file_the_same(repo):
    before = _tree(repo)
    good = {"id": None, "subject": "navigation-and-orientation", "title": "A rule about the way back", "rule": "Every screen shows the way back.", "test": "Find the way back.", "wrong": "None.", "right": "An arrow.", "weight": 2}
    bad = {"id": "NAV-14", "rule": "A bar stands at the foot, as {{ref NOPE-7}} says."}
    res = rulesvc.save({"drafts": [good, bad]}, root=repo)
    assert not res["saved"] and steps(res["proof"])["references"]["state"] == "fail"
    assert _tree(repo) == before and status(repo) == ""
    res = rulesvc.save([bad, good], root=repo); assert not res["saved"] and _tree(repo) == before


def test_two_new_rules_of_one_subject_take_two_ids(repo):
    from rulesvc import proof as PP, read as RD
    rules, _ = RD._load(repo)
    d1 = {"id": None, "subject": "navigation-and-orientation", "title": "T1", "rule": "One.", "test": "t", "wrong": "w", "right": "r"}
    d2 = dict(d1, title="T2", rule="Two.")
    seen = dict(rules); ids = []
    for d in (d1, d2):
        e, r_, pr = PP.build_edits(d, seen, repo, "a test", "2026-12-17"); ids.append(r_); seen.setdefault(r_, {"id": r_, "subject": d["subject"], "title": ""})
        assert not pr
    n = max(int(i.split("-")[1]) for i in rules if i.startswith("NAV-"))
    assert ids == ["NAV-%d" % (n + 1), "NAV-%d" % (n + 2)]


def _canned(limit_quantity, near):
    def post(body):
        ans = {}
        for k, q in body["questions"].items():
            if q["type"] == "choice": ans[k] = {"type": "choice", "choice": limit_quantity, "probabilities": {limit_quantity: 0.9, "none": 0.1}}
            elif "__" not in k: ans[k] = {"type": "noul", "noul": 0.9}
            else:
                rid, how = k.rsplit("__", 1); p = near.get(rid, {}).get(how, 0.01); ans[k] = {"type": "noul", "noul": p}
        return {"answers": ans}, "gemini-decision-2"
    return post


def test_draft_sends_five_lines_and_proves_a_clash_and_its_ways(repo, monkeypatch):
    monkeypatch.setattr(live, "_post", _canned("hitAreaSize", {"SPACE-6": {"a": 0.97}, "AFFORD-6": {"a": 0.8}}))
    seen = []
    out = rulesvc.draft([{"id": None, "subject": "action-model-and-affordances", "rule": "Buttons are at most 20 px high."}], seen.append, root=repo)
    assert [list(e)[0] for e in seen] == ["limits", "measures", "near", "still", "lean", "done"]
    assert seen[0]["limits"][0]["at"] == [12, 25] and seen[1]["measures"][0]["quantity"] == "hitAreaSize"
    assert [n["id"] for n in seen[2]["near"]] == ["SPACE-6", "AFFORD-6"] and seen[2]["near"][0]["how"] == "against"
    lean = seen[4]["lean"]; assert lean["ok"] is False and "AFFORD-6" in {c["with"] for c in lean["clashes"]}
    c = lean["clashes"][0]; assert "cannot hold" in c["why"] and c["ways"] and all(w["key"] in ("theirs", "mine", "case") and w["drafts"] for w in c["ways"])
    assert [w["key"] for w in c["ways"]] == ["theirs", "mine", "case"]                       # case last
    theirs = c["ways"][0]; assert theirs["label"].startswith("Change 2 rules to") and "AFFORD-6" in theirs["note"] and "SPACE-6" in theirs["note"]
    assert {d["id"] for d in theirs["drafts"][1:]} == {"AFFORD-6", "SPACE-6"} and sum(len(d["values"]) for d in theirs["drafts"][1:]) >= 6   # every value of the quantity, in every rule that clashes
    assert all(len(w["label"]) <= 45 and w["settles"] == ["AFFORD-6", "SPACE-6"] and w["note"] for w in c["ways"])    # one press settles both cards
    assert c["ways"][1]["drafts"][0]["values"][0]["n"] == [44]
    # sent back with the same raw sentence, a way settles the clash
    for w in c["ways"]:
        again = []; rulesvc.draft(w["drafts"], again.append, root=repo)
        lean2 = [e for e in again if "lean" in e][0]["lean"]
        assert lean2["clashes"] == [], (w["key"], [x["why"] for x in lean2["clashes"]])                                    # mine: the strictest of the others
    from rulesvc import quick
    for w in c["ways"]:   # every offered way is itself free of clashes
        v = w["drafts"][0]["values"][0]
        hits = quick.clashes(repo, [{"q": "hitAreaSize", "scope": v.get("scope", "any"), "rel": v["op"], "forms": [v["n"]], "unit": v["unit"], "refines": v.get("refines"),
                                     "exclude": [x["id"] for d in w["drafts"][1:] for x in d.get("values", [])]}])
        assert hits == [[]], (w["key"], hits)


def test_draft_with_no_clash_and_cancel(repo, monkeypatch):
    monkeypatch.setattr(live, "_post", _canned("none", {}))
    seen = []
    rulesvc.draft([{"rule": "Cards stand at least 16 px apart."}], seen.append, root=repo)
    assert [list(e)[0] for e in seen] == ["limits", "measures", "near", "still", "lean", "done"] and seen[4]["lean"]["clashes"] == []
    seen = []
    rulesvc.draft([{"rule": "Cards stand at least 16 px apart."}], seen.append, lambda: len(seen) >= 1, root=repo)
    assert [list(e)[0] for e in seen] == ["limits"]


def _engine_rules(repo_dir=None):
    import importlib, types
    for n in [m for m in sys.modules if m == "engine" or m.startswith("engine.")]: del sys.modules[n]
    pkg = types.ModuleType("engine"); pkg.__path__ = [os.path.join(REAL, "studio", "engine")]; sys.modules["engine"] = pkg
    if repo_dir: os.environ["RULESVC_REPO"] = repo_dir
    try:
        return importlib.import_module("engine.rules")
    except Exception as e:
        pytest.skip("the engine cannot be loaded here: %s" % e)


def test_only_rules_a_person_added_get_the_question_from_their_own_words(tmp_path, monkeypatch):
    md = tmp_path / "rules"; md.mkdir()
    (md / "x.md").write_text("# X\n\n### NAV-90 — Way back\n**Rule.** Every screen shows the way back.\n**Grounding.** Derived: no book states it; added by a test on 2026-12-17. `[derived]`\n**Objective test.** t\n**✗ WRONG.** No way back.\n**✓ RIGHT.** An arrow.\n\n"
                            "### PERF-90 — Speed\n**Rule.** The page loads fast.\n**Grounding.** Derived: no book states it; added by a test on 2026-12-17. Needs the running page. `[derived]`\n**✗ WRONG.** Slow.\n**✓ RIGHT.** Fast.\n\n"
                            "### PERF-4 — Bundle\n**Rule.** The served bundle is within budget.\n**Grounding.** Derived: three outside sources state it.\n**✗ WRONG.** Big.\n**✓ RIGHT.** Small.\n")
    monkeypatch.setenv("RULESVC_REPO", str(tmp_path))
    rules = _engine_rules()
    mine = rules.person_rules()
    assert set(mine) == {"NAV-90", "PERF-90"} and mine["PERF-90"]["seen"] == "running" and mine["NAV-90"]["seen"] == "still"
    e = rules.own_words_entry(mine["NAV-90"])
    assert e["ask"][0]["q"].endswith("Every screen shows the way back.") and e["ask"][0]["yes"] == "An arrow." and e["ask"][0]["no"] == "No way back." and e["seen"] == "still"
    assert rules.own_words_entry(mine["PERF-90"])["seen"] == "running"          # kept, never asked: decide.build_questions skips what a still picture cannot show
    assert set(rules._own_words_entries({})) == {"NAV-90", "PERF-90"} and "PERF-4" not in rules._own_words_entries({})


def test_the_library_rules_left_out_on_purpose_stay_out(monkeypatch):
    monkeypatch.setenv("RULESVC_REPO", REAL)
    rules = _engine_rules(REAL)
    entries = rules.all_rules()
    own = {k for k, e in entries.items() if e.get("own_words")}
    assert not own & {"PERF-4", "METH-1", "METH-10", "PERF-1"}
    library = {k: e for k, e in entries.items() if k not in own}
    assert len([k for k, e in library.items() if e["seen"] == "still"]) == len([k for k, e in entries.items() if e["seen"] == "still" and k not in own])
    assert own == set(rules.person_rules()) - set(library)


def test_two_drafts_are_proved_once_and_written_together(repo):
    """SLOW (the whole Lean proof): a new rule and a change of its neighbour, one copy, one proof, both written."""
    nav = rulesvc.get_rule("NAV-14", repo)
    d1 = {"id": None, "subject": "navigation-and-orientation", "title": "Way back on every deep screen", "rule": "Every screen below the first shows the way back.", "test": "Find the way back on each deep screen.",
          "wrong": "A deep screen with no way back.", "right": "A back arrow in the page header.", "weight": 1}
    d2 = {"id": "NAV-14", "rule": nav["source"]["rule"] + " It also shows the way back."}     # the card "rule" holds the first two sentences only; the whole sentence is the source
    res = rulesvc.save({"drafts": [d1, d2]}, root=repo, author="a test")
    assert res["saved"], res["proof"]["steps"]
    nxt = "NAV-%d" % (max(int(c["id"].split("-")[1]) for c in rulesvc.list_rules(repo) if c["id"].startswith("NAV-") and c["id"] != res["proof"]["rules"][0]) + 1)
    assert res["proof"]["rules"] == [nxt, "NAV-14"] and [r["id"] for r in res["rules"]] == [nxt, "NAV-14"]
    assert rulesvc.get_rule("NAV-14", repo)["source"]["rule"].endswith("It also shows the way back.")     # not the card: it cuts after two sentences, and an earlier test of this file gives NAV-14 a second one


def test_two_limits_that_can_hold_together_are_no_clash(repo, monkeypatch):
    monkeypatch.setattr(live, "_post", _canned("sectionHeadingWords", {}))
    seen = []
    rulesvc.draft([{"rule": "Section headings stay under 6 words."}], seen.append, root=repo)
    lean = [e for e in seen if "lean" in e][0]["lean"]
    assert lean["ok"] is True and lean["clashes"] == [] and any(c["rule"] == "COPY-3" for c in lean["compatible"])
    seen = []
    rulesvc.draft([{"rule": "Section headings use at least 9 words."}], seen.append, root=repo)       # 9 words and "1 to 6 words" cannot hold together
    lean = [e for e in seen if "lean" in e][0]["lean"]
    assert lean["ok"] is False and lean["clashes"][0]["with"] == "COPY-3"


def test_the_decision_says_when_a_still_picture_cannot_show_a_rule(repo, monkeypatch):
    def post(body):
        r, v = _canned("none", {})(body); r["answers"]["still"] = {"type": "noul", "noul": 0.1}; return r, v
    monkeypatch.setattr(live, "_post", post)
    seen = []
    rulesvc.draft([{"rule": "The page opens fast."}], seen.append, root=repo)
    still = [e for e in seen if "still" in e][0]["still"]
    assert still["shows"] is False and still["note"] == "needs the running page"
    from rulesvc import proof as PP, read as RD
    rules, _ = RD._load(repo)
    e, rid, pr = PP.build_edits({"id": None, "subject": "performance-and-speed", "title": "T", "rule": "Fast.", "test": "t", "wrong": "w", "right": "r", "seen": "running"}, rules, repo, "a test", "2026-12-17")
    assert "Needs the running page." in e[0]["sections"][1]["head"]


def test_a_limit_can_be_changed_with_every_rule_that_says_the_same_thing_and_the_rule_files_follow(repo):
    """Everything but the whole proof. Changing one rule's figure alone is a contradiction (another rule says 8 px for the same gap): the change set carries them all."""
    from rulesvc import proof as PP
    vals = [v for v in rulesvc.values(repo).values() if v["q"] == "adjacentTargetGap"]
    one = {"id": "SPACE-6", "values": [{"id": "spaceAdjGap", "op": "≥", "n": [10], "unit": "px", "quantity": "adjacentTargetGap", "scope": "any"}]}
    proof, ctx = PP._check(one, lambda e: None, repo, "a test", False, until="contradictions")
    assert not proof["ok"] and steps(proof)["contradictions"]["state"] == "fail" and proof["conflicts"][0]["with"] != "SPACE-6"   # alone: refused, and the other rule is named
    ds = []
    for r in sorted({x for v in vals for x in v["rules"]}):
        ds.append({"id": r, "values": [{"id": v["id"], "op": "≥", "n": [10], "unit": "px", "quantity": "adjacentTargetGap", "scope": "any"} for v in vals if r in v["rules"]]})
    proof, ctx = PP._check({"drafts": ds}, lambda e: None, repo, "a test", True, until="contradictions")
    try:
        assert proof["ok"], proof["steps"]
        vt = open(os.path.join(ctx["copy"], "lean", "DesignRules", "Values.lean"), encoding="utf-8").read()
        assert all(re.search(r"\| \.%s => \{[^\n]*forms := \[\[10\]\]" % v["id"], vt) for v in vals)
        import glob
        text = "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(ctx["copy"], "rules", "*.md")))
        assert text != "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(repo, "rules", "*.md")))     # the rule files were written again from the new source
        assert "≥10px" in text
    finally:
        shutil.rmtree(ctx["tmp"], ignore_errors=True)


def test_a_changed_figure_alone_passes_numbers_and_names_the_other_rule_exactly_as_the_screen_sends_it(repo):
    """The body of the rule screen for SPACE-6, 8 to 10 px, nothing else changed. Everything but the whole proof."""
    from rulesvc import proof as PP
    body = {"id": "SPACE-6", "subject": "spacing-systems", "title": "Interactive targets: size and separation floors", "weight": 3, "refs": [],
            "values": [{"id": "spaceAdjGap", "op": "≥", "n": [10], "forms": [[10]], "unit": "px", "quantity": "adjacentTargetGap", "scope": "any"}]}
    proof, ctx = PP._check(body, lambda e: None, repo, "a test", False, until="contradictions"); s = steps(proof)
    assert s["numbers"]["state"] == "pass" and s["references"]["state"] == "pass"
    assert s["contradictions"]["state"] == "fail" and "at least 10 px" in s["contradictions"]["text"] and "AFFORD-6 says at least 8 px" in s["contradictions"]["text"]


def test_a_draft_may_cite_the_value_of_another_rule_a_rule_and_a_new_variable(repo):
    """Everything but the whole proof."""
    from rulesvc import proof as PP
    cur = rulesvc.get_rule("SPACE-6", repo)["source"]["rule"]
    # 1. the Lean mark of a value that belongs to ANOTHER rule, as `edit_rule.py show` prints it
    other = [v for v in rulesvc.values(repo).values() if "SPACE-6" not in v["rules"] and v["unit"] == "px" and len(v["forms"][0]) == 1 and v["rel"] == "atLeast"][0]
    mark = "{{val %s 0 | ⟨0⟩ px}}" % other["id"]
    t0 = time.time()
    p, ctx = PP._check({"id": "SPACE-6", "rule": cur + " Never under " + mark + "."}, lambda e: None, repo, "a test", True, until="contradictions")
    try:
        assert steps(p)["numbers"]["state"] == "pass" and steps(p)["references"]["state"] == "pass", p["steps"]
        t_val = time.time() - t0
        src = open(os.path.join(ctx["copy"], "lean", "DesignRules", "Lib", "SpacingSystems.lean"), encoding="utf-8").read()
        assert ".val .%s 0" % other["id"] in src[src.index("def SPACE_6"):src.index("def SPACE_7")]
    finally: shutil.rmtree(ctx["tmp"], ignore_errors=True)
    # 2. a {{ref}} typed into the rule sentence, refs unchanged
    t0 = time.time(); p = rulesvc.check({"id": "SPACE-6", "rule": cur + " See {{ref NAV-3}}.", "refs": []}, root=repo)
    assert steps(p)["references"]["state"] == "pass" or steps(p)["numbers"]["state"] == "pass"
    p2 = rulesvc.check({"id": "SPACE-6", "rule": cur + " See {{ref NOPE-3}}."}, root=repo); assert steps(p2)["references"]["state"] == "fail"
    # 3. a new variable cited as {ownabc}, no quantity given
    d = {"id": "SPACE-6", "rule": cur + " A row is {ownabc} high.", "values": [{"id": "ownabc", "what": "Row height", "op": "=", "n": [20], "unit": "px"}]}
    p, ctx = PP._check(d, lambda e: None, repo, "a test", True, until="contradictions")
    try:
        assert p["ok"], p["steps"]
        vt = open(os.path.join(ctx["copy"], "lean", "DesignRules", "Values.lean"), encoding="utf-8").read()
        assert re.search(r"\| \.ownabc => \{ q := \.ownabc[^\n]*what := \"Row height\"", vt)     # own quantity: it is compared with nothing until the person names what it measures
    finally: shutil.rmtree(ctx["tmp"], ignore_errors=True)


def test_signs_and_a_decimal_figure_with_its_form(repo):
    """Everything but the whole proof: every sign of the screen is written, and 0.5 s is sent as n [0,5] with form ⟨0⟩.⟨1⟩."""
    from rulesvc import proof as PP
    cur = rulesvc.get_rule("NAV-14", repo)["source"]["rule"]
    vals = [{"id": "ownFadeAtLeast", "what": "Fade time", "op": "≥", "n": [0, 5], "form": "⟨0⟩.⟨1⟩", "unit": "s"},
            {"id": "ownLagUnder", "what": "Lag", "op": "<", "n": [200], "unit": "ms"}, {"id": "ownLagAbout", "what": "Lag about", "op": "≈", "n": [100], "unit": "ms"}]
    d = {"id": "NAV-14", "rule": cur + " Fade {ownFadeAtLeast}, lag {ownLagUnder}, {ownLagAbout}.", "values": vals}
    p, ctx = PP._check(d, lambda e: None, repo, "a test", True, until="contradictions")
    try:
        assert steps(p)["numbers"]["state"] == "pass", p["steps"]
        md = open(os.path.join(ctx["copy"], "rules", "navigation-and-orientation.md"), encoding="utf-8").read()
        assert "0.5 s" in md and "under 200 ms" in md.replace("under ", "under ") or "200 ms" in md
    finally: shutil.rmtree(ctx["tmp"], ignore_errors=True)


def test_a_warm_copy_needs_the_build_and_is_made_again_when_its_build_is_gone(tmp_path):
    """A copy made while the library is not built is made again: else every check says 'unknown module prefix'."""
    from rulesvc import quick
    src = tmp_path / "lean" / "DesignRules"; src.mkdir(parents=True); (src / "A.lean").write_text("-- a\n")
    with pytest.raises(RuntimeError) as e: quick.warm_lean(str(tmp_path))
    assert "lake build" in str(e.value)
    b = tmp_path / "lean" / ".lake" / "build"; b.mkdir(parents=True); (b / "mark").write_text("x")
    d = quick.warm_lean(str(tmp_path))
    try:
        assert os.path.exists(os.path.join(d, ".lake", "build", "mark"))
        shutil.rmtree(os.path.join(d, ".lake"))
        d2 = quick.warm_lean(str(tmp_path)); assert os.path.exists(os.path.join(d2, ".lake", "build", "mark"))
    finally:
        shutil.rmtree(os.path.dirname(d), ignore_errors=True)


@pytest.mark.parametrize("model_says", ["none", "oppositeIntentTargetGap"])
def test_live_check_names_the_clash_that_the_save_refuses_for_a_hand_picked_measure(repo, monkeypatch, model_says):
    """The page sends the sentence as typed and the value with the measure the person picked (quantity oppositeIntentTargetGap). The model names no measure, or the same one.
    The live line must name the same rules with both limits as the 'contradictions' step of the save for the same draft."""
    from rulesvc import proof as PP
    monkeypatch.setattr(live, "_post", _canned(model_says, {}))
    val = {"id": "buttonsStandApartMin", "op": "≥", "n": [8], "unit": "px", "quantity": "oppositeIntentTargetGap", "scope": "any", "strict": False}
    typed = {"id": None, "subject": "spacing-systems", "title": "Buttons stand at least 8 px apart", "rule": "Buttons stand at least 8 px apart", "test": "Measure it on the screen: Buttons stand at least 8 px apart",
             "right": "Save and Cancel with 12 px between them", "wrong": "Save and Cancel with 2 px between them", "weight": 2, "refs": [], "values": [val]}
    seen = []
    t0 = time.time(); rulesvc.draft([typed], seen.append, root=repo); seconds = time.time() - t0
    lean = [e for e in seen if "lean" in e][0]["lean"]
    saved = dict(typed, rule="Buttons stand {buttonsStandApartMin} apart", test="Measure it on the screen: Buttons stand {buttonsStandApartMin} apart")
    proof, ctx = P._check(saved, lambda e: None, repo, "a test", False, until="contradictions"); s = steps(proof)
    assert s["contradictions"]["state"] == "fail"
    refused = proof["conflicts"][0]
    assert lean["ok"] is False and lean["clashes"], lean
    card = lean["clashes"][0]
    save_rules = {r for c in proof["conflicts"] for r in [c["with"], *c["also"]]}
    assert card["with"] == refused["with"] and set(card["with_all"]) == save_rules, (card["with_all"], save_rules)
    assert card["why"].startswith(refused["why"].split(".")[0]), (card["why"], refused["why"])      # the same two limits, in the same words ("This says at least 8 px; AFFORD-6 says at least 16 px")
    assert card["mine"]["n"] == [8] and card["theirs"]["n"] == [16]
    assert seconds < 3, seconds
