import os
from pathlib import Path
import subprocess
import sys
import unittest

GAME = Path(__file__).resolve().parents[1] / "proyectos/triqui/triquitriqui.py"


def play(moves):
    result = subprocess.run(
        [sys.executable, str(GAME)],
        input="\n".join(moves) + "\n",
        capture_output=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        check=True,
        timeout=5,
    )
    return result.stdout


class TriquiTests(unittest.TestCase):
    def test_invalid_moves_do_not_change_turn(self):
        output = play(["a b", "3 0", "0 0", "0 0", "1 0", "0 1", "1 1", "0 2"])
        self.assertIn("Lugar ocupado", output)
        self.assertIn("JUGADOR X HA GANADO", output)

    def test_draw(self):
        output = play(["0 0", "0 1", "0 2", "1 1", "1 0", "1 2", "2 1", "2 0", "2 2"])
        self.assertIn("EMPATE", output)
        self.assertNotIn("HA GANADO", output)
