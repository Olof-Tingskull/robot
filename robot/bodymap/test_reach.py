"""How far the fingers reach round a standing thing: plain geometry, no physics engine needed."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from robot.bodymap.reach import round_it            # noqa: E402


class Reach(unittest.TestCase):
    def test_the_fingers_go_right_round_a_narrow_thing_and_not_round_a_wide_one(self):
        self.assertGreater(round_it(36)["round_deg"], 180)          # past its front: where the thumb would press
        self.assertLess(round_it(66)["round_deg"], 180)
        self.assertAlmostEqual(round_it(105)["round_deg"], 90, delta=3)   # just to its far side
        widths = [20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120]
        rounds = [round_it(w)["round_deg"] for w in widths]
        self.assertEqual(rounds, sorted(rounds, reverse=True))      # the wider the thing, the less far round

    def test_the_last_segment_presses_a_medium_thing_into_the_palm_and_a_wide_one_out_of_the_hand(self):
        self.assertGreater(round_it(76)["into_palm"], 0.5)
        self.assertLess(round_it(90)["into_palm"], 0.5)
        self.assertLess(round_it(120)["into_palm"], 0)

    def test_a_tight_curl_takes_more_pull_than_a_loose_one(self):
        self.assertGreater(round_it(36)["curl_N"], round_it(66)["curl_N"])
        self.assertAlmostEqual(round_it(66)["curl_N"], 12.0, delta=0.5)   # the old standard pull is the curl round a 66 mm thing


if __name__ == "__main__":
    unittest.main()
