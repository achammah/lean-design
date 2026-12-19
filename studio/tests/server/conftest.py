import io
import os
import sys
from pathlib import Path

import pytest
from PIL import Image

STUDIO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDIO))


@pytest.fixture(autouse=True)
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("STUDIO_HOME", str(tmp_path))
    monkeypatch.setenv("LEAN_ENGINE", "fake")
    monkeypatch.setenv("LEAN_RULES", "fake")
    monkeypatch.delenv("LEAN_TOKEN", raising=False)
    monkeypatch.delenv("LEAN_ALLOWED_HOSTS", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("LEAN_FAKE_DELAY", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))  # no real key file is read
    from server import ports, service
    ports.reset()
    from server import calllog
    calllog._rows.clear()
    service._gate = None
    yield tmp_path


@pytest.fixture
def make_client():
    from fastapi.testclient import TestClient
    from server.app import build_app
    clients = []

    def make(**kw):
        c = TestClient(build_app(), base_url="http://127.0.0.1:8620", **kw)
        c.__enter__()
        clients.append(c)
        return c
    yield make
    for c in clients:
        c.__exit__(None, None, None)


@pytest.fixture
def client(make_client):
    return make_client()


def png_bytes(w=1200, h=800, color=(240, 240, 250)) -> bytes:
    b = io.BytesIO()
    Image.new("RGB", (w, h), color).save(b, "PNG")
    return b.getvalue()


@pytest.fixture
def png():
    return png_bytes()
