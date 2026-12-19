"""A test that is not a live test sees no key, even when LEAN_KEYS_DIR outside points at a folder with key files."""
import os
import subprocess
import sys
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[2]


def test_probe_a_non_live_test_has_no_key():
    from engine import paths
    from server import config
    assert paths.gemini_key() is None and not config.gemini_key_present()
    assert not (paths.key_file().parent / "gemini.key").exists()


def test_a_folder_with_key_files_outside_is_not_seen(tmp_path):
    folder = tmp_path / "outside"
    folder.mkdir()
    (folder / "gemini.key").write_text("dummy-key-for-the-isolation-test\n")
    (folder / "stripe-test.key").write_text("dummy-stripe-for-the-isolation-test\n")
    env = {k: v for k, v in os.environ.items() if k not in ("GEMINI_API_KEY", "LEAN_KEYS_DIR_OUTSIDE")}
    env["LEAN_KEYS_DIR"] = str(folder)
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                        "tests/server/test_keys_isolation.py::test_probe_a_non_live_test_has_no_key"],
                       cwd=STUDIO, env=env, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0 and "1 passed" in r.stdout, r.stdout[-800:] + r.stderr[-400:]


PROBE_LIVE = """
import json, os, pytest
from pathlib import Path
OUT = Path(os.environ["PROBE_OUT"])
def note(k):
    d = json.loads(OUT.read_text()) if OUT.exists() else {}
    d[k] = os.environ.get("LEAN_KEYS_DIR"); OUT.write_text(json.dumps(d))
@pytest.fixture(scope="module")
def mod_fx():
    note("live_module_setup")
    yield
    note("live_module_teardown")
@pytest.fixture
def fn_fx():
    note("live_function_setup")
    yield
    note("live_function_teardown")
def test_probe(mod_fx, fn_fx):
    note("live_call")
"""
PROBE_PLAIN = PROBE_LIVE.replace("live_", "plain_")


def test_a_live_module_has_the_outside_folder_in_setup_call_and_teardown_and_a_plain_one_after_it_has_none(tmp_path):
    import json
    (tmp_path / "conftest.py").write_text("exec(compile(open(%r).read(), %r, 'exec'))\n" % ((str(STUDIO / "tests" / "conftest.py"),) * 2))
    (tmp_path / "test_probe_live.py").write_text(PROBE_LIVE)
    (tmp_path / "test_probe_zz_plain.py").write_text(PROBE_PLAIN)
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "gemini.key").write_text("dummy-key-for-the-live-probe\n")
    out = tmp_path / "out.json"
    env = {k: v for k, v in os.environ.items() if k not in ("GEMINI_API_KEY", "LEAN_KEYS_DIR_OUTSIDE")}
    env.update(LEAN_KEYS_DIR=str(outside), PROBE_OUT=str(out))
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--rootdir", str(tmp_path), str(tmp_path)],
                       cwd=tmp_path, env=env, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0 and "2 passed" in r.stdout, r.stdout[-800:] + r.stderr[-400:]
    got = json.loads(out.read_text())
    for k in ("live_module_setup", "live_function_setup", "live_call", "live_function_teardown", "live_module_teardown"):
        assert got[k] == str(outside), (k, got)
    for k in ("plain_module_setup", "plain_function_setup", "plain_call", "plain_function_teardown", "plain_module_teardown"):
        assert got[k] and got[k] != str(outside) and not (Path(got[k]) / "gemini.key").exists(), (k, got)
