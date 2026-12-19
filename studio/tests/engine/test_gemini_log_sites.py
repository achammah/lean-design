"""The two call sites of the Gemini try log: the Decider gets the emit of the reading, and timings carry its table."""
import inspect

from engine import perceive, pipeline


def test_the_decider_is_made_with_the_emit_of_the_reading():
    assert "Decider(emit=emit)" in inspect.getsource(perceive.perceive)


def test_the_timings_carry_the_table_of_the_decider():
    assert 'times["gemini"] = decider.table()' in inspect.getsource(pipeline.assess)
