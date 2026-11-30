"""Tests for Member 1: Turing Machine core logic, state management, transitions."""
import tempfile
import unittest
from pathlib import Path

from TMsim.machine import (
    TuringMachine, InvalidStateError, InvalidTransitionError,
    InvalidInputError, TransitionNotFoundError, StepLimitExceeded,
)

ROOT = Path(__file__).resolve().parents[1]
CODES = ROOT / 'codes'

ALPHABET = {'0', '1', '>', '_'}
STATES = {'Qinit', 'Q1', 'Q2', 'Qhalt'}
INVERSE = {
    ('Qinit', '>'): ('Q1', '>', 'S'),
    ('Q1', '>'): ('Q1', '>', 'R'),
    ('Q1', '0'): ('Q1', '0', 'R'),
    ('Q1', '1'): ('Q1', '1', 'R'),
    ('Q1', '_'): ('Q2', '_', 'S'),
    ('Q2', '_'): ('Q2', '_', 'L'),
    ('Q2', '0'): ('Q2', '1', 'L'),
    ('Q2', '1'): ('Q2', '0', 'L'),
    ('Q2', '>'): ('Qhalt', '>', 'S'),
}


def tape_content(tape):
    """Symbols written after the start symbol, without trailing blanks."""
    symbols = []
    node = tape.first
    while node is not None:
        symbols.append(node.symbol)
        node = node.next
    text = ''.join(symbols)
    return text[text.index('>') + 1:].rstrip('_')


def make(transitions=None, states=None, alphabet=None, num_tapes=1):
    return TuringMachine(num_tapes, alphabet or ALPHABET, states or STATES,
                         INVERSE if transitions is None else transitions)


class CoreTests(unittest.TestCase):

    def test_initial_configuration(self):
        tm = make()
        self.assertEqual(tm.state, 'Qinit')
        self.assertEqual(tm.steps, 0)
        self.assertIsNone(tm.previous_state)
        self.assertEqual(tm.get_config(), ('Qinit', '>'))

    def test_load_input_keeps_head_on_start_symbol(self):
        tm = make()
        tm.load_input('01')
        self.assertEqual(tm.get_config(), ('Qinit', '>'))
        self.assertEqual(tape_content(tm.tapes[0]), '01')

    def test_inverse_machine_output(self):
        tm = make()
        tm.load_input('000101')
        self.assertEqual(tm.run(), 'HALTED')
        self.assertEqual(tape_content(tm.tapes[0]), '111010')

    def test_reset_restores_initial_configuration(self):
        tm = make()
        tm.load_input('01')
        tm.run()
        tm.reset('11')
        self.assertEqual(tm.state, 'Qinit')
        self.assertEqual(tm.steps, 0)
        self.assertEqual(tape_content(tm.tapes[0]), '11')


class StateManagementTests(unittest.TestCase):

    def test_missing_initial_state(self):
        with self.assertRaises(InvalidStateError):
            make(states={'Q1', 'Q2', 'Qhalt'}, transitions={})

    def test_missing_halting_state(self):
        with self.assertRaises(InvalidStateError):
            make(states={'Qinit', 'Q1'}, transitions={})

    def test_undeclared_state_in_transition(self):
        with self.assertRaises(InvalidStateError):
            make(transitions={('Qinit', '>'): ('Qmissing', '>', 'S')})

    def test_set_state_tracks_previous(self):
        tm = make()
        tm.set_state('Q1')
        self.assertEqual((tm.previous_state, tm.state), ('Qinit', 'Q1'))
        with self.assertRaises(InvalidStateError):
            tm.set_state('Qnope')

    def test_accept_and_reject_results(self):
        for name, expected in (('Qaccept', 'ACCEPTED'), ('Qreject', 'REJECTED')):
            tm = TuringMachine(1, ALPHABET, {'Qinit', name},
                               {('Qinit', '>'): (name, '>', 'S')})
            self.assertEqual(tm.run(), expected)
            self.assertTrue(tm.is_halted)


class TransitionTests(unittest.TestCase):

    def test_make_step_returns_applied_transition(self):
        tm = make()
        t = tm.make_step()
        self.assertEqual(t['from_state'], 'Qinit')
        self.assertEqual(t['to_state'], 'Q1')
        self.assertEqual(t['moves'], ('S',))
        self.assertEqual(tm.last_transition, t)

    def test_missing_transition_is_also_keyerror(self):
        tm = make(transitions={('Qinit', '>'): ('Q1', '>', 'R')})
        tm.make_step()  # now in Q1 reading '_'
        with self.assertRaises(TransitionNotFoundError):
            tm.make_step()
        with self.assertRaises(KeyError):  # ExecutionEngine relies on this
            tm.make_step()

    def test_invalid_move_rejected_at_build_time(self):
        with self.assertRaises(InvalidTransitionError):
            make(transitions={('Qinit', '>'): ('Q1', '>', 'X')})

    def test_unknown_symbol_rejected(self):
        with self.assertRaises(InvalidTransitionError):
            make(transitions={('Qinit', '>'): ('Q1', '2', 'R')})

    def test_wrong_arity_rejected(self):
        with self.assertRaises(InvalidTransitionError):
            make(transitions={('Qinit', '>'): ('Q1', '>', 'R')}, num_tapes=2)

    def test_halting_state_cannot_have_transitions(self):
        with self.assertRaises(InvalidTransitionError):
            make(transitions={('Qhalt', '>'): ('Q1', '>', 'S')})

    def test_invalid_input_symbol(self):
        tm = make()
        with self.assertRaises(InvalidInputError):
            tm.load_input('012')
        with self.assertRaises(InvalidInputError):
            tm.load_input('0>1')

    def test_step_limit(self):
        loop = {('Qinit', '>'): ('Qinit', '>', 'S')}
        tm = make(transitions=loop)
        with self.assertRaises(StepLimitExceeded):
            tm.run(max_steps=50)
        self.assertEqual(tm.steps, 50)


class ExampleMachineTests(unittest.TestCase):
    """Every machine shipped in codes/ must still load and halt."""

    CASES = {
        '1tape_inverse.txt': ('0101', 'HALTED'),
        '1tape_successor.txt': ('1011', 'HALTED'),
        '1tape_palindrome.txt': ('0110', 'ACCEPTED'),
        '1tape_0equals1.txt': ('0011', 'ACCEPTED'),
        '2tapes_inverse.txt': ('0101', 'HALTED'),
        '3tapes_xor.txt': ('01#11', 'HALTED'),
    }

    def test_examples(self):
        for name, (inp, expected) in self.CASES.items():
            with self.subTest(machine=name):
                tm = TuringMachine.from_txt(str(CODES / name))
                tm.load_input(inp)
                self.assertEqual(tm.run(max_steps=10000), expected)

    def test_successor_value(self):
        tm = TuringMachine.from_txt(str(CODES / '1tape_successor.txt'))
        tm.load_input('1011')
        tm.run()
        self.assertEqual(tape_content(tm.tapes[0]), '1100')


# Validation tests contributed by Member 3 (Muskan)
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


if __name__ == '__main__':
    unittest.main()
