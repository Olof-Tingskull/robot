"""The network that answers the notebook too (robot/grip/twin.py, decide.py): the parts that need no trained weights."""
import unittest

import numpy as np

from robot.grip import decide as D
from robot.grip import twin as T

#       a number, a yes-or-no, a clock, then a word of three
LAY = {"names": ["a number", "touched", "a clock", "step = ''", "step = 'close'", "step = 'in'"],
       "whole": [1, 2], "clocks": [2], "words": [[3, 3]], "decided": [1, 2, 3, 4, 5],
       "step": [3, ["", "close", "in"]], "empty": [0.0, 0.0, 0.0, 1.0, 0.0, 0.0]}
BEFORE = np.array([[0.0, 0, 0, 1, 0, 0], [0.3, 0, 1, 0, 0, 1], [0.3, 0, 2, 0, 1, 0]], float)     # '' -> in -> close
AFTER = np.array([[0.3, 0, 1, 0, 0, 1], [0.3, 0, 2, 0, 1, 0], [0.3, 1, 3, 0, 1, 0]], float)


class Choices(unittest.TestCase):
    def setUp(self):
        self.spec = D.laid(LAY, BEFORE, AFTER)

    def test_every_decided_entry_is_a_choice(self):
        self.assertEqual([(g["kind"], g["n"]) for g in self.spec], [("word", 3), ("value", 2), ("clock", 4)])
        self.assertEqual(D.width(self.spec), 9)

    def test_the_loudest_choice_wins_and_a_clock_does_what_is_said(self):
        y = np.array([0.0, 2.0, 1.0, 0.0, 3.0, 0.0, 5.0, 0.0, 0.0])              # the word: close; touched: yes; the clock: ticks on
        new = D.put(self.spec, LAY, BEFORE[1], D.chosen(self.spec, BEFORE[1], y))[0]
        self.assertEqual(new.tolist(), [1.0, 2.0, 0.0, 1.0, 0.0])                # (touched, the clock, the word's three places)
        y[5:9] = [0.0, 0.0, 0.0, 9.0]                                            # the clock: starts again at one
        self.assertEqual(D.put(self.spec, LAY, BEFORE[1], D.chosen(self.spec, BEFORE[1], y))[0][1], 1.0)

    def test_a_step_only_follows_a_step_it_was_seen_to_follow(self):
        y = np.array([0.0, 1.0, 9.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0])              # the word said loudest is "in" …
        cls = D.chosen(self.spec, BEFORE[2], y)                                  # … but from "close" only "close" was seen
        self.assertEqual(int(cls[0, 0]), 1)
        self.assertEqual(int(D.chosen(self.spec, BEFORE[2], y, follow=False)[0, 0]), 2)

    def test_the_row_given_is_not_changed(self):
        row = BEFORE[1].copy()
        D.put(self.spec, LAY, row, D.chosen(self.spec, row, np.ones(9)))
        self.assertEqual(row.tolist(), BEFORE[1].tolist())


class Step(unittest.TestCase):
    def test_an_empty_notebook_is_in_no_step(self):
        self.assertEqual(T.step_of(LAY["empty"], LAY), "")


class Seen(unittest.TestCase):
    def test_where_the_thing_was_first_seen_is_kept_from_take_on(self):
        a = {"thing": [[0.1, 0.2, 0.3], [1.0, 0.0, 0.0, 0.0]]}
        b = {"thing": [[0.5, 0.2, 0.3], [1.0, 0.0, 0.0, 0.0]]}
        note = T.seen({}, "take", a)
        note = T.seen(note, "take", b)
        note = T.seen(note, "hold", b)
        self.assertEqual(note["seen0"][0], [0.1, 0.2, 0.3])
        self.assertEqual(T.seen(note, "take", b)["seen0"][0], [0.5, 0.2, 0.3])  # a new take sees it anew


if __name__ == "__main__":
    unittest.main()
