"""A picture that shows another screen is one media part for every later step: the naming step does not rename it, nothing
inside it is read as a part of the page, and no part, word or piece of the page lies inside its box. A fake model answers, so no money is spent."""
import pytest
from PIL import Image, ImageDraw, ImageFont

from engine import decide, framing, perceive
from engine.boxes import inside

INNER = [400, 150, 1250, 850]


class FakeDecider:
    """Answers every question with its first option (a choice), 1.5 (a score) or 0.5 (a yes)."""
    model, tokens, calls, errors, dollars = "fake", 0, 0, [], 0.0

    def ask(self, image, questions):
        out = {}
        for key, q in questions.items():
            options = [k for k in (q.get("criteria") or {}) if k != "none"] or ["none"]
            if q.get("type") == "score":
                out[key] = {"score": 1.5}
            else:
                out[key] = {"choice": options[0], "probabilities": {k: (1.0 if k == options[0] else 0.0) for k in (q.get("criteria") or {options[0]: 1})}, "p": 1.0, "confidence": 1.0}
        return out


def page():
    image = Image.new("RGB", (1600, 1000), (245, 245, 245))
    d = ImageDraw.Draw(image)
    big, small = ImageFont.load_default(size=20), ImageFont.load_default(size=12)
    for i, word in enumerate(["Dashboard", "Projects", "Reports", "Billing", "Settings", "Support", "Account", "Team"]):
        d.text((30, 60 + 50 * i), word, fill=(30, 30, 30), font=big)
    for i, word in enumerate(["Overview", "Activity", "Members", "Help"]):
        d.text((420 + 200 * i, 30), word, fill=(30, 30, 30), font=big)
    for i in range(10):
        d.text((1290, 150 + 60 * i), "Note number %d" % i, fill=(30, 30, 30), font=big)
    d.rectangle(INNER, fill=(205, 205, 205), outline=(90, 90, 90), width=2)
    for i in range(5):
        d.text((INNER[0] + 20 + 150 * i, INNER[1] + 10), "Menu %d" % i, fill=(20, 20, 20), font=small)
    for r in range(22):
        d.text((INNER[0] + 40, INNER[1] + 60 + r * 30), "Inner line of text number %d here" % r, fill=(20, 20, 20), font=small)
    return image


def finder(image):
    return [{"kind": "canvas", "box": INNER, "p": 0.9},
            {"kind": "list-item", "box": [INNER[0] + 30, INNER[1] + 60, INNER[0] + 600, INNER[1] + 100], "p": 0.8}]


@pytest.fixture(autouse=True)
def fake_requests(monkeypatch):
    monkeypatch.setattr(decide, "request", lambda decider, inputs, questions: decider.ask(None, questions))


def test_the_picture_of_a_screen_is_media_and_nothing_inside_it_is_read():
    seen = perceive.perceive(page(), decider=FakeDecider(), finder=finder)
    screens = [p for p in seen.parts if p.get("screen")]
    assert len(screens) == 1 and screens[0]["k"] == "media" and perceive.noun_of(screens[0]) == "Picture of a screen"
    box = screens[0]["b"]
    assert not [p for p in seen.parts if p is not screens[0] and inside(p["b"], box, 0.6)]
    assert not [w for w in seen.words if inside(w["box"], box, 0.6)]
    assert not [b for key in ("images", "signs", "boxes") for b in seen.pieces.get(key, []) if inside(b, box, 0.6)]
    assert not any(p["k"] == "canvas" for p in seen.parts)


def test_a_plain_page_has_no_screen_part():
    image = Image.new("RGB", (800, 600), (245, 245, 245))
    ImageDraw.Draw(image).text((40, 40), "Hello world", fill=(0, 0, 0), font=ImageFont.load_default(size=20))
    seen = perceive.perceive(image, decider=FakeDecider(), finder=lambda im: [])
    assert not [p for p in seen.parts if p.get("screen")]
