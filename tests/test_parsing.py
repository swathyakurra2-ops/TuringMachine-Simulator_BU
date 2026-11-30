import unittest

from TMsim.parsing import (
    parse_string,
    parse_text,
    get_delta_dict
)


class ParsingTests(unittest.TestCase):

    def test_parse_string(self):
        result = parse_string("{0,1,2}")
        self.assertEqual(result, {"0", "1", "2"})

    def test_parse_text(self):
        lines = [
            "NUM_TAPES = 1\n",
            "ALPHABET = {0, 1, >, _}\n",
            "STATES = {Qinit, Q1, Qhalt}\n",
            "TRANSITION_FUNC =\n",
            "(Qinit, >) --> (Q1, >, R)\n"
        ]

        num_tapes, alphabet, states, transitions = parse_text(lines)

        self.assertEqual(num_tapes, 1)
        self.assertEqual(alphabet, {"0", "1", ">", "_"})
        self.assertEqual(states, {"Qinit", "Q1", "Qhalt"})
        self.assertEqual(len(transitions), 1)

    def test_get_delta_dict(self):
        transitions = [
            "(Q1, 0) --> (Q1, 1, R)"
        ]

        alphabet = {"0", "1"}

        result = get_delta_dict(transitions, alphabet)

        self.assertIn(("Q1", "0"), result)
        self.assertEqual(
            result[("Q1", "0")],
            ("Q1", "1", "R")
        )
    
    def test_wildcard_transition(self):
        transitions = [
            "(Q1, *) --> (Q2, *, R)"
        ]
        alphabet = {"0", "1", "_"}
        result = get_delta_dict(transitions, alphabet)
        self.assertEqual(len(result), 3)
        for symbol in alphabet:
            self.assertIn(("Q1", symbol), result)
            self.assertEqual(
                result[("Q1", symbol)],
                ("Q2", symbol, "R")
            )

    def test_parse_multi_tape_text(self):
        lines = [
            "NUM_TAPES = 2\n",
            "ALPHABET = {0, 1, >, _}\n",
            "STATES = {Qinit, Q1, Qhalt}\n",
            "TRANSITION_FUNC =\n",
            "(Qinit, >, >) --> (Q1, >, >, S, S)\n"
        ]

        num_tapes, alphabet, states, transitions = parse_text(lines)

        self.assertEqual(num_tapes, 2)
        self.assertEqual(alphabet, {"0", "1", ">", "_"})
        self.assertEqual(states, {"Qinit", "Q1", "Qhalt"})
        self.assertEqual(len(transitions), 1)
        self.assertIn("(Qinit,>,>)", transitions[0])

    def test_invalid_num_tapes(self):
        lines = [
                "NUM_TAPES = 0\n",
                "ALPHABET = {0, 1, >, _}\n",
                "STATES = {Qinit, Qhalt}\n",
                "TRANSITION_FUNC =\n",
                "(Qinit, >) --> (Qhalt, >, S)\n"
                ]
        with self.assertRaises(ValueError):
            parse_text(lines)



if __name__ == "__main__":
    unittest.main()