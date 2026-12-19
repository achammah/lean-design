"""find_border gives one answer for one picture in every process (a tie between two border colours never depends on the order of a set of strings,
which depends on PYTHONHASHSEED)."""
import subprocess
import sys
from pathlib import Path

STUDIO = Path(__file__).resolve().parents[2]
SCRIPT = """
import numpy as np
from engine import tagging
rgb = np.full((100, 100, 3), 255, dtype=np.uint8)
rgb[20, 20:80] = (233, 233, 233); rgb[79, 20:80] = (233, 233, 233)      # top and bottom lines: one colour
rgb[20:80, 20] = (232, 232, 234); rgb[20:80, 79] = (232, 232, 234)      # left and right lines: another colour, 2 sides against 2
print(repr(tagging.find_border(rgb, (20, 20, 80, 80), 1.0)))
"""


def test_a_tie_between_two_border_colours_is_the_same_in_every_process():
    answers = {}
    for seed in range(1, 9):
        done = subprocess.run([sys.executable, "-c", SCRIPT], cwd=STUDIO, env={"PYTHONHASHSEED": str(seed), "PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"},
                              capture_output=True, text=True, timeout=120)
        assert done.returncode == 0, done.stderr
        answers[seed] = done.stdout.strip()
    assert len(set(answers.values())) == 1, "find_border gives %s under the hash seeds %s" % (sorted(set(answers.values())), answers)
