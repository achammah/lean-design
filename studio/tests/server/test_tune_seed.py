"""Tune online: with no pool in the data folder, the studio's own 24 designs (tune/seed/) are the pool. S1 to S5."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

import pytest

from server import taste

STUDIO = Path(__file__).resolve().parents[2]
SEED = STUDIO / "tune" / "seed"
HOST = re.compile(r"https?://([^/\s\"'<>)\]]*)", re.I)


def example_host(host):
    """An address host the seed may hold: none at all, or an example domain."""
    host = host.split("@")[-1].split(":")[0].lower()
    return host == "" or host in ("example.com", "example.org", "example.net") or host.endswith((".example", ".example.com", ".example.org", ".example.net"))


@pytest.fixture(autouse=True)
def online(monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")


def seed_hashes():
    return {str(p.relative_to(SEED)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(SEED.rglob("*")) if p.is_file()}


def test_s1_empty_data_folder_lists_the_seed_sets_and_serves_pictures(client, env):
    assert not (env / "data" / "tune" / "pool.json").exists()
    r = client.get("/api/tune/sets")
    assert r.status_code == 200
    sets = r.json()
    assert len(sets) == 4 and all(s["count"] == 6 for s in sets)
    for s in sets:
        pair = client.get("/api/tune/next", params={"set": s["id"]}).json()["pair"]
        for d in pair:
            img = client.get(d["pic"])
            assert img.status_code == 200 and img.headers["content-type"] == "image/jpeg" and img.content[:2] == b"\xff\xd8"
    pool = json.loads((SEED / "pool.json").read_text())
    assert len(pool["designs"]) == 24
    for d in pool["designs"]:
        assert client.get("/api/tune/pic/" + d["id"]).status_code == 200


def test_s1b_a_private_studio_with_no_pool_still_lists_no_sets(client, monkeypatch):
    monkeypatch.delenv("STUDIO_PUBLIC")
    assert client.get("/api/tune/sets").json() == []


def test_s2_a_pick_is_saved_in_the_person_folder_and_the_seed_does_not_change(client, env):
    before = seed_hashes()
    pair = client.get("/api/tune/next").json()["pair"]
    a, b = pair[0]["id"], pair[1]["id"]
    assert client.post("/api/tune/pick", json={"a": a, "b": b, "winner": a, "ms": 500}).status_code == 200
    saved = list((env / "data" / "tune" / "people").glob("*/picks.jsonl"))
    assert len(saved) == 1 and json.loads(saved[0].read_text().splitlines()[0])["winner"] == a
    assert seed_hashes() == before
    assert not list(SEED.rglob("*.tmp")) and not list(SEED.rglob("people"))


def test_s3_the_fit_runs_from_the_seed_readings(client, env):
    for _ in range(taste.START):
        pair = client.get("/api/tune/next").json()["pair"]
        r = client.post("/api/tune/pick", json={"a": pair[0]["id"], "b": pair[1]["id"], "winner": pair[0]["id"], "ms": 400})
        assert r.status_code == 200
    taste.wait_fits()
    s = client.get("/api/tune/state").json()
    assert s["picks"] == taste.START and s["counted"] == taste.START
    assert s["fit"]["status"] in ("ready", "unusable"), s["fit"]
    assert not taste._fit_error
    assert list((env / "data" / "tune" / "people").glob("*/weights.json"))


def test_s4_a_pool_in_the_data_folder_wins_over_the_seed(client, env):
    d = env / "data" / "tune"
    (d / "pics").mkdir(parents=True)
    (d / "pool.json").write_text(json.dumps({"designs": [{"id": "x1", "picture": "x1.jpg", "set": "mine", "source": "t", "shape": "wide", "size": [3, 3]},
                                                        {"id": "x2", "picture": "x2.jpg", "set": "mine", "source": "t", "shape": "wide", "size": [3, 3]}],
                                             "sets": [{"id": "mine", "name": "Mine", "count": 2}]}))
    sets = client.get("/api/tune/sets").json()
    assert [s["id"] for s in sets] == ["mine"]
    assert client.get("/api/tune/pic/ld-dashboard-clean").status_code == 404
    assert taste.readings() == {}


def test_s5_every_seed_file_is_in_git_and_names_no_outside_source():
    files = subprocess.run(["git", "-C", str(STUDIO), "ls-files", "--", "tune/seed"], capture_output=True, text=True, check=True).stdout.split()
    on_disk = sorted(str(p.relative_to(STUDIO)) for p in SEED.rglob("*") if p.is_file())
    assert on_disk and sorted(files) == on_disk, set(on_disk) ^ set(files)
    for name in ("pool.json", "readings.json", "README.md"):
        text = (SEED / name).read_text()
        assert [h for h in HOST.findall(text) if not example_host(h)] == []
    assert {d["source"] for d in json.loads((SEED / "pool.json").read_text())["designs"]} == {"Lean Design"}
    assert json.loads((SEED / "pool.json").read_text())["designs"][0]["source"] == "Lean Design"
    assert all(p.stat().st_size < 300_000 for p in (SEED / "pics").glob("*.jpg"))


def test_s5b_the_host_check_tells_an_example_domain_from_another():
    assert HOST.findall("see https://shop.example.com/x and http://other.io/y") == ["shop.example.com", "other.io"]
    assert example_host("shop.example.com") and example_host("") and not example_host("other.io")
