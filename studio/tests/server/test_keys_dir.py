"""One rule gives the folder of the key files: $LEAN_KEYS_DIR, else ~/.lean-design. Every place that reads a key file uses it."""
import re
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[2]


def test_the_folder_variable_is_honoured(monkeypatch, tmp_path):
    from engine import paths
    from server import config
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("LEAN_KEYS_DIR", str(tmp_path / "k"))
    (tmp_path / "k").mkdir()
    (tmp_path / "k" / "gemini.key").write_text("key-in-the-named-folder-0123\n")
    assert paths.gemini_key() == "key-in-the-named-folder-0123" and config.gemini_key_present()


def test_unset_or_empty_gives_dot_lean_design_in_home(monkeypatch, tmp_path):
    from engine import paths
    from server import config, credits
    for n in ("GEMINI_API_KEY", "STRIPE_SECRET_KEY", "STRIPE_KEY_FILE"):
        monkeypatch.delenv(n, raising=False)
    monkeypatch.setenv("HOME", str(tmp_path / "h"))
    (tmp_path / "h" / ".lean-design").mkdir(parents=True)
    (tmp_path / "h" / ".lean-design" / "gemini.key").write_text("key-in-the-home-folder-0123\n")
    (tmp_path / "h" / ".lean-design" / "stripe-test.key").write_text("sk_test_home_folder\n")
    for value in (None, "  "):
        if value is None:
            monkeypatch.delenv("LEAN_KEYS_DIR", raising=False)
        else:
            monkeypatch.setenv("LEAN_KEYS_DIR", value)
        assert paths.gemini_key() == "key-in-the-home-folder-0123" and config.gemini_key_present()
        assert credits.stripe_key() == "sk_test_home_folder"


def test_the_gemini_key_is_read_from_that_folder(monkeypatch, tmp_path):
    from engine import paths
    from server import config, secrets
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("LEAN_KEYS_DIR", str(tmp_path / "k"))
    assert paths.gemini_key() is None and not config.gemini_key_present()
    (tmp_path / "k").mkdir()
    (tmp_path / "k" / "gemini.key").write_text("AAAA-file-key-0123456789\n")
    assert paths.gemini_key() == "AAAA-file-key-0123456789"
    assert config.gemini_key_present()
    assert secrets.redact("x AAAA-file-key-0123456789 y") == "x [key removed] y"


def test_the_gemini_key_order_is_person_then_environment_then_file(monkeypatch, tmp_path):
    from engine import paths
    monkeypatch.setenv("LEAN_KEYS_DIR", str(tmp_path))
    (tmp_path / "gemini.key").write_text("from-the-file-0123456789")
    assert paths.gemini_key() == "from-the-file-0123456789"
    monkeypatch.setenv("GEMINI_API_KEY", "from-the-env-0123456789")
    assert paths.gemini_key() == "from-the-env-0123456789"
    tok = paths.PERSON_KEY.set("from-the-person-0123456789")
    try:
        assert paths.gemini_key() == "from-the-person-0123456789"
    finally:
        paths.PERSON_KEY.reset(tok)


def test_the_stripe_key_order_and_folder(monkeypatch, tmp_path):
    from server import credits
    for n in ("STRIPE_SECRET_KEY", "STRIPE_KEY_FILE"):
        monkeypatch.delenv(n, raising=False)
    monkeypatch.setenv("LEAN_KEYS_DIR", str(tmp_path / "k"))
    assert credits.stripe_key() == ""
    (tmp_path / "k").mkdir()
    (tmp_path / "k" / "stripe-test.key").write_text("sk_test_from_folder\n")
    assert credits.stripe_key() == "sk_test_from_folder"
    other = tmp_path / "other.key"
    other.write_text("sk_test_from_file_var\n")
    monkeypatch.setenv("STRIPE_KEY_FILE", str(other))
    assert credits.stripe_key() == "sk_test_from_file_var"
    monkeypatch.setenv("STRIPE_SECRET_KEY", "sk_test_from_env")
    assert credits.stripe_key() == "sk_test_from_env"


def test_the_names_to_scrub_include_the_generic_and_the_listed_names(monkeypatch):
    from server import secrets
    monkeypatch.setenv("PLATFORM_API_KEY", "platform-secret-value-1")
    monkeypatch.setenv("LEAN_SCRUB_NAMES", "OLD_NAME_A, OLD_NAME_B")
    monkeypatch.setenv("OLD_NAME_A", "old-secret-value-a-1")
    monkeypatch.setenv("OLD_NAME_B", "old-secret-value-b-1")
    out = secrets.redact("a platform-secret-value-1 b old-secret-value-a-1 c old-secret-value-b-1 d")
    assert "secret-value" not in out


def test_no_code_or_doc_names_another_key_folder():
    """No code or doc sends a key file to a hidden folder of the home other than ~/.lean-design."""
    other = re.compile(r"-secrets\b|~/\.[\w-]*(?:secret|key)[\w-]*")
    home_dot = re.compile(r'Path\.home\(\) */ *"\.(?!lean-design)')
    hits = []
    for top in ("server", "engine/paths.py", "run.sh", "README.md", "CONTRACT.md", "docs/ENGINE.md", "web/docs", "keysdir.py"):
        base = STUDIO / top
        for p in ([base] if base.is_file() else base.rglob("*")):
            if p.suffix not in {".py", ".sh", ".md", ".js", ".json"} or "__pycache__" in p.parts:
                continue
            for i, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
                if len(line) < 2000 and (other.search(line) or (".key" in line and home_dot.search(line))):
                    hits.append(f"{p.relative_to(STUDIO)}:{i}")
    assert not hits, hits
