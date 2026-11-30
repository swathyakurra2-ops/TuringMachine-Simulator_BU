
import unittest
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout

from TMsim.machine import TuringMachine
from TMsim.execution import ExecutionEngine
from TMsim.visualization import TerminalVisualizer

ROOT = Path(__file__).resolve().parents[1]


class VisualizationTests(unittest.TestCase):

    def create_engine(self, filename, input_string):
        machine = TuringMachine.from_txt(
            str(ROOT / "codes" / filename)
        )
        machine.load_input(input_string)

        return ExecutionEngine(
            machine,
            input_string=input_string,
            max_steps=10000,
            delay=0
        )

    def get_output(self, visualizer):
        output = StringIO()
        with redirect_stdout(output):
            visualizer.display_all()
        return output.getvalue()

    def test_initial_display(self):
        engine = self.create_engine(
            "1tape_inverse.txt", "0101"
        )
        output = self.get_output(TerminalVisualizer(engine))

        self.assertIn("TURING MACHINE SIMULATOR", output)
        self.assertIn("CURRENT STATE", output)
        self.assertIn("TAPE 1", output)

    def test_transition_display(self):
        engine = self.create_engine(
            "1tape_inverse.txt", "0101"
        )
        engine.execute_step()

        output = self.get_output(TerminalVisualizer(engine))

        self.assertIn("STATE CHANGE", output)
        self.assertIn("READ SYMBOL", output)
        self.assertIn("WRITE SYMBOL", output)
        self.assertIn("MOVEMENT", output)

    def test_head_indicator(self):
        engine = self.create_engine(
            "1tape_inverse.txt", "0101"
        )
        output = self.get_output(TerminalVisualizer(engine))

        self.assertIn("▼", output)

    def test_two_tape_display(self):
        engine = self.create_engine(
            "2tapes_inverse.txt", "0101"
        )
        output = self.get_output(TerminalVisualizer(engine))

        self.assertIn("TAPE 1", output)
        self.assertIn("TAPE 2", output)

    def test_three_tape_display(self):
        engine = self.create_engine(
            "3tapes_xor.txt", "01#11"
        )
        output = self.get_output(TerminalVisualizer(engine))

        self.assertIn("TAPE 1", output)
        self.assertIn("TAPE 2", output)
        self.assertIn("TAPE 3", output)

    def test_step_counter(self):
        engine = self.create_engine(
            "1tape_inverse.txt", "0101"
        )

        engine.execute_step()
        engine.execute_step()

        self.assertEqual(engine.machine.steps, 2)

        output = self.get_output(TerminalVisualizer(engine))
        self.assertIn("2", output)


if __name__ == "__main__":
    unittest.main()
