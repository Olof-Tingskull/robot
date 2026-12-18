"""The five levels, by the worst of a thing's tries."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from robot.grip.levels import did, level            # noqa: E402


def check(passed=14, pushed=3.0, after=2.0, why=None):
    return {"passed": passed, "of": 14, "pushed_mm": [1.0, pushed], "after_mm": [1.0, after], "why": why or {}}


class Levels(unittest.TestCase):
    def test_clean_moved_and_failing(self):
        lim = {"pushed_mm": 10.0, "after_mm": 10.0}
        self.assertEqual(level(check(), lim)["level"], "clean")
        self.assertEqual(level(check(pushed=10.3), lim)["level"], "moves")
        self.assertIn("11 mm", level(check(pushed=10.3), lim)["says"])       # never "pushed up to 10 mm" over a 10 mm limit
        self.assertEqual(level(check(after=40.2), lim)["level"], "moves")
        self.assertEqual(level(check(passed=13, why={"slipped in the hand": 1}), lim)["level"], "fails")
        self.assertIn("slips", level(check(passed=13, why={"slipped in the hand": 1}), lim)["says"])
        self.assertEqual(level(check(passed=0, why={"never lifted": 14}), lim)["says"], "Never gets it off the table.")

    def test_a_try_that_fails_may_still_have_got_the_job_done(self):
        lim = {"pushed_mm": 10.0, "after_mm": 10.0, "near_mm": 30.0}
        self.assertTrue(did("slipped in the hand (1.6 mm, 5.1°); put down 15.5 mm off", lim))
        self.assertTrue(did("the thumb pointed 6.7 mm backwards", lim))
        self.assertFalse(did("slipped in the hand (9.0 mm, 8.2°); put down 62.0 mm off", lim))
        self.assertFalse(did("slipped in the hand (26.7 mm, 19.9°); left leaning 90.0°", lim))
        self.assertFalse(did("not lifted", lim))
        self.assertFalse(did("dropped while carried", lim))

    def test_done_untidily_only_when_every_failing_try_got_it_done(self):
        lim = {"pushed_mm": 10.0, "after_mm": 10.0, "near_mm": 30.0}
        tries = [{"ok": True}] * 12 + [{"ok": False, "did": True}, {"ok": False, "did": True}]
        c = {**check(passed=12, why={"slipped in the hand": 2}), "tries": tries}
        self.assertEqual(level(c, lim)["level"], "rough")
        c["tries"] = tries[:13] + [{"ok": False, "did": False, "why": "not lifted"}]
        self.assertEqual(level(c, lim)["level"], "fails")
        self.assertIn("In 1 more", level(c, lim)["says"])
        c["tries"] = tries[:13] + [{"ok": False, "did": False, "why": "dropped while carried"}]    # off the table every time
        self.assertEqual(level(c, lim)["level"], "lifted")


if __name__ == "__main__":
    unittest.main()
