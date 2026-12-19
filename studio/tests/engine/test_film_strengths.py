"""A strength whose place lies wholly inside a film or photo, on no text and no button, is dropped like a change."""
from engine import consolidate
from engine.tagged import Element, Fact, Ink, Screen


def with_media():
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure = {}
    s.elements = [Element(id="media-1", kind="media", name="Film or photo", level="molecule", box=(0, 0, 500, 400)),
                  Element(id="media-1.value-1", kind="value", name="Value", level="atom", box=(100, 100, 150, 130), parent="media-1", text="88:88"),
                  Element(id="card-1", kind="card", name="Card", level="molecule", box=(600, 100, 900, 300)),
                  Element(id="card-1.value-1", kind="value", name="Value", level="atom", box=(620, 120, 700, 150), parent="card-1", text="12", ink=Ink(size=20))]
    return s


def test_a_place_inside_a_media_part_is_not_a_place_unless_it_is_words_or_a_button():
    s = with_media()
    assert consolidate.on_media(s, s.get("media-1.value-1")) and not consolidate.on_media(s, s.get("card-1.value-1"))
    s.elements.append(Element(id="hero-1", kind="hero", name="Hero", level="organism", box=(0, 0, 500, 100)))
    s.elements.append(Element(id="media-1.button-1", kind="button", name="Button", level="atom", box=(10, 10, 80, 40), parent="hero-1", text="Play"))
    assert not consolidate.on_media(s, s.get("media-1.button-1"))


def test_a_strength_that_lies_wholly_inside_a_photo_is_dropped():
    from engine import decide
    s = with_media()
    verdicts = {"DATA-2": {"v": "kept", "p": 0.9, "yes": {}, "cut": {}, "real": {}, "facts": [Fact(says="One figure leads", holds=True, at=["media-1.value-1"])]},
                "TYPE-2": {"v": "kept", "p": 0.9, "yes": {}, "cut": {}, "real": {}, "facts": [Fact(says="Body", holds=True, at=["card-1.value-1"])]}}
    _, strengths, _ = consolidate.build((1000, 600), s, decide.Decision(verdicts=verdicts), {})
    assert [x["rule"] for x in strengths] == ["TYPE-2"] and verdicts["DATA-2"]["where"] == []


def test_a_widget_that_holds_words_stays_a_part_over_a_wallpaper():
    from engine import framing
    parts = [{"id": 0, "k": "media", "b": [0, 0, 1000, 600]}, {"id": 1, "k": "card", "b": [100, 100, 400, 300]}, {"id": 2, "k": "chart", "b": [500, 100, 900, 400]}]
    pieces = {"images": [], "signs": [], "boxes": []}
    kept = framing.mask_media(parts, pieces, [[120, 120, 300, 140]])                     # words lie in the card, none in the chart
    assert [p["k"] for p in kept] == ["media", "card"]
