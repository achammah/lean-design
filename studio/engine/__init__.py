"""Lean Design Studio engine: a screenshot goes in, one complete Assessment comes out.

    engine.assess(image, emit, system="lean", writer=None) -> Assessment
    engine.frames(image, emit) -> [{"kind", "box", "p"}]       the YOLO frame finder alone
    engine.draw(line, width=320) -> SVG text                   one arrangement line drawn
    engine.read_layout(image, level) -> {"line", "kind", "name", "p"}
    engine.types(level=None) -> the built-in types with svg and count
    engine.systems                                             the types of a person's atomic system
The contract is studio/CONTRACT.md."""
from . import systems
from .pipeline import AssessError, assess, frames
from .builtin_types import level_counts, types
from .layout import draw, read_layout

__all__ = ["assess", "frames", "draw", "read_layout", "systems", "types", "level_counts", "AssessError"]
