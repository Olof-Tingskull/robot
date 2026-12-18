"""The network's own arithmetic, without the physics engine and without trained weights: an answer written as a row
of numbers and read back is the same answer; a recorded tick read back is the same tick; the same question gets the
same row."""
import unittest
from types import SimpleNamespace

import numpy as np

try:
    from robot.grip import network as N
    from robot.bodymap import old
except ModuleNotFoundError:                              # the old project's hand (and its physics engine) is not on this Python
    N = None


def _sense(rng):
    q = rng.standard_normal(4)
    feel = SimpleNamespace(pads=rng.random(19), pull=rng.random(3) * 40, close=rng.random(3), servos=rng.random(3), tips=rng.random(5),
                           joints=rng.random(21))
    hand = [rng.random(3).tolist(), (q / np.linalg.norm(q)).tolist()]
    return {"dt": 0.01, "feel": feel, "hand": hand, "hand_told": [(np.array(hand[0]) + 0.001).tolist(), hand[1]],
            "thing": [rng.random(3).tolist(), [1.0, 0.0, 0.0, 0.0]], "on_table": True}


@unittest.skipIf(N is None, "needs the Python that has the old project's hand")
class Network(unittest.TestCase):
    def setUp(self):
        self.rng = np.random.default_rng(3)
        self.given = {"shape": "cylinder", "rests": "standing", "size_mm": [36, 85], "from": "side", "weight_g": 100}

    def _out(self, sense, moves=True, pulls=True):
        to = None
        if moves:
            turn = old.quat_mul(np.array(sense["hand_told"][1]), N._quat(np.array([0.002, -0.001, 0.003])))
            to = [(np.array(sense["hand_told"][0]) + np.array([0.0004, -0.0002, 0.0001])).tolist(), turn.tolist()]
        return {"fingers": old.Command(close=(0.3, 0.1, 0.2), spread=0.05, swing=0.26, lift=1.4), "hand_to": to, "done": False,
                "says": "", "stop_pull_N": 120.0 if pulls else None, "pull_N": [12.0, 3.0] if pulls else None}

    def test_an_answer_written_and_read_back_is_the_same(self):
        for moves, pulls in ((True, True), (False, False)):
            sense = _sense(self.rng)
            out = self._out(sense, moves, pulls)
            back = N.said(N.answer(out, sense), sense)
            self.assertEqual(back["hand_to"] is None, not moves)
            self.assertEqual(back["stop_pull_N"] is None, not pulls)
            np.testing.assert_allclose([*back["fingers"].close, back["fingers"].spread, back["fingers"].swing, back["fingers"].lift],
                                       [0.3, 0.1, 0.2, 0.05, 0.26, 1.4], atol=1e-9)
            if moves:
                np.testing.assert_allclose(back["hand_to"][0], out["hand_to"][0], atol=1e-9)
                self.assertGreater(abs(float(np.dot(back["hand_to"][1], out["hand_to"][1]))), 1.0 - 1e-9)
            if pulls:
                self.assertAlmostEqual(back["stop_pull_N"], 120.0)
                np.testing.assert_allclose(back["pull_N"], [12.0, 3.0], atol=1e-9)

    def test_the_wrist_is_never_taught_or_told_a_jump(self):
        sense = _sense(self.rng)
        out = self._out(sense)
        out["hand_to"][0] = (np.array(sense["hand_told"][0]) + np.array([0.05, 0.0, -0.02])).tolist()   # 54 mm off: grip's place beside a strayed hand
        y = N.answer(out, sense)
        top = N.numbers()["limit"]["step_mm"]
        self.assertAlmostEqual(float(np.linalg.norm(y[6:9])), top)                      # (the row's unit is the millimetre)
        np.testing.assert_allclose(y[6:9] / top, old.mat_from_quat(np.array(sense["hand_told"][1])).T @ np.array([0.05, 0.0, -0.02]) / np.hypot(0.05, 0.02), atol=1e-9)
        y[6:9] *= 30.0                                                                  # a network that asks for a jump is not obeyed
        back = N.said(y, sense)
        self.assertAlmostEqual(float(np.linalg.norm(np.array(back["hand_to"][0]) - np.array(sense["hand_told"][0]))) * 1000.0, top)

    def test_a_recorded_tick_read_back_is_the_same_tick(self):
        sense = _sense(self.rng)
        out = self._out(sense)
        row = N.recorded("take", sense, out)
        self.assertEqual(len(row), 95)
        note = N.begin({}, "take", sense)
        np.testing.assert_allclose(N.asked("take", N.thing_row(self.given), N.sense_of(row), N.begin({}, "take", N.sense_of(row))),
                                   N.asked("take", N.thing_row(self.given), sense, note), atol=1e-12)
        np.testing.assert_allclose(N.answer(N.out_of(row), N.sense_of(row)), N.answer(out, sense), atol=1e-12)

    def test_the_same_question_gets_the_same_row_and_changes_nothing(self):
        sense, note = _sense(self.rng), {"order": "take", "t": 0.5, "seen0": [[0.0, 0.0, 0.05], [1.0, 0.0, 0.0, 0.0]], "last": [0.0] * N.LAST}
        a = N.asked("take", N.thing_row(self.given), sense, N.begin(note, "take", sense))
        b = N.asked("take", N.thing_row(self.given), sense, N.begin(note, "take", sense))
        np.testing.assert_array_equal(a, b)
        self.assertEqual(note["t"], 0.5)
        self.assertEqual(len(a), 105)

    def test_a_new_order_starts_its_clock_and_take_remembers_where_the_thing_is_seen(self):
        sense = _sense(self.rng)
        note = N.begin({}, "take", sense)
        self.assertAlmostEqual(note["t"], 0.01)
        self.assertEqual(note["seen0"][0], sense["thing"][0])
        later = _sense(self.rng)
        held = N.begin(note, "hold", later)
        self.assertAlmostEqual(held["t"], 0.01)
        self.assertEqual(held["seen0"][0], sense["thing"][0])


if __name__ == "__main__":
    unittest.main()
