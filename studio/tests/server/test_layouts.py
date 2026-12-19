"""Real screens of a layout: the link from the atlas, one screen of a product before a second one, and no path out of the folder."""
import json

import pytest
from PIL import Image

from server import config, layouts


@pytest.fixture
def library(tmp_path, monkeypatch):
    app = tmp_path / "app"
    (app / "data").mkdir(parents=True)
    (app / "shots" / "f").mkdir(parents=True)
    part = ["side-nav", [0.0, 0.0, 0.25, 1.0], "side-nav--words", 1, "a menu", "c(label*)"]
    pics = {"a1": {"n": "One: an app", "d": "desktop", "u": "https://x.example/1", "t": ["s-landing"], "a": [0.0, 0.0, 1.0, 1.0], "s": [1600, 1000], "c": [part], "y": ""},
            "a2": {"n": "One: an app", "d": "desktop", "u": "https://x.example/2", "t": [], "a": [0.0, 0.0, 1.0, 1.0], "s": [1600, 1000], "c": [part], "y": ""},
            "b1": {"n": "Two — admin", "d": "phone", "u": "file:///secret", "t": [], "a": [0.1, 0.0, 0.5, 1.0], "s": [1600, 1000], "c": [part], "y": ""},
            "gone": {"n": "Three", "d": "desktop", "u": "", "t": [], "a": [0.0, 0.0, 1.0, 1.0], "s": [1600, 1000], "c": [part], "y": ""}}
    (app / "data" / "atlas-pictures.js").write_text("window.ATLAS.pics=" + json.dumps(pics) + ";")
    for i in ("a1", "a2", "b1"):
        Image.new("RGB", (1600, 1000), "#abc").save(app / "shots" / "f" / f"{i}.jpg")
    monkeypatch.setattr(config, "app_dir", lambda: app)
    monkeypatch.setattr(config, "data_dir", lambda: tmp_path / "data")
    monkeypatch.setattr(layouts, "_cache", {"mtime": None, "pics": {}, "by": {}})
    return tmp_path


def test_one_screen_of_each_product_first_and_only_those_with_a_picture(library):
    r = layouts.examples("side-nav--words")
    assert r["total"] == 3 and [i["id"] for i in r["items"]] == ["a1", "b1", "a2"]
    assert r["items"][0]["box"] == [0.0, 0.0, 0.25, 1.0] and r["items"][1]["product"] == "Two" and r["items"][1]["page"] is None


def test_a_page_type_and_a_kind_also_find_their_screens(library):
    assert layouts.examples("s-landing")["total"] == 1 and layouts.examples("side-nav")["total"] == 3 and layouts.examples("nothing")["items"] == []


def test_the_picture_is_cut_to_the_screen_and_no_other_file_is_read(library):
    import io
    assert Image.open(io.BytesIO(layouts.picture("b1"))).size == (800, 1000)
    assert layouts.picture("../../secret") is None and layouts.picture("gone") is None


def test_a_copy_without_the_library_answers_empty(library, monkeypatch, tmp_path):
    monkeypatch.setattr(config, "app_dir", lambda: tmp_path / "none")
    monkeypatch.setattr(layouts, "_cache", {"mtime": None, "pics": {}, "by": {}})
    assert layouts.examples("side-nav") == {"total": 0, "items": []}
