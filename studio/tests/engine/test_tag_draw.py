"""The picture with the parts drawn on it never stops a reading, also when a part carries a box of height -0.1 px."""
from PIL import Image

from engine import tag
from engine.tagged import Element, Screen


def test_a_part_with_an_upside_down_box_is_drawn_and_the_reading_goes_on():
    picture = Image.new("RGB", (800, 700), "white")
    screen = Screen(800, 700, elements=[
        Element("user-1", "user", "User", "molecule", (700.0, 10.0, 740.0, 46.0)),
        Element("user-1.text-block-2", "text-block", "Text block", "molecule", (364.3, 592.2, 571.0, 592.1), parent="user-1"),   # 0.1 px upside down
        Element("form-1.label-1", "label", "Label", "atom", (30.0, 80.0, 20.0, 70.0)),                                        # both sides the wrong way round
    ])
    drawn = tag.draw_names(picture, screen)
    assert drawn.size == picture.size
    assert screen.get("user-1.text-block-2").box == (364.3, 592.2, 571.0, 592.1)       # the drawing changes no part
