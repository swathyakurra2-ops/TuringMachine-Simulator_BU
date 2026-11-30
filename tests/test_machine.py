
import unittest
import tempfile
from pathlib import Path

from TMsim.machine import TuringMachine


class MachineValidationTests(unittest.TestCase):

    def load_machine(self, content):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid_machine.txt"
            path.write_text(content)
            return TuringMachine.from_txt(str(path))

    def test_invalid_initial_state(self):
        content = """\
NUM_TAPES = 1
ALPHABET = {0, 1, >, _}
STATES = {Q0, Qhalt}
TRANSITION_FUNC =
(Q0, >) --> (Qhalt, >, S)
"""
        with self.assertRaises(ValueError):
            self.load_machine(content)

    def test_missing_start_symbol(self):
        content = """\
NUM_TAPES = 1
ALPHABET = {0, 1, _}
STATES = {Qinit, Qhalt}
TRANSITION_FUNC =
(Qinit, _) --> (Qhalt, _, S)
"""
        with self.assertRaises(ValueError):
            self.load_machine(content)
    
    def test_undefined_transition_state(self):
        content = """\
NUM_TAPES = 1
ALPHABET = {0, 1, >, _}
STATES = {Qinit, Qhalt}
TRANSITION_FUNC =
(Qbad, >) --> (Qhalt, >, S)
"""
        with self.assertRaises(ValueError):
            self.load_machine(content)

    def test_invalid_movement_direction(self):
        content = """\
NUM_TAPES = 1
ALPHABET = {0, 1, >, _}
STATES = {Qinit, Qhalt}
TRANSITION_FUNC =
(Qinit, >) --> (Qhalt, >, X)
"""
        with self.assertRaises(ValueError):
            self.load_machine(content)



if __name__ == "__main__":
    unittest.main()
