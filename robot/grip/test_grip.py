"""Grip is one function: the same question gets the same answer, nothing it is given is changed, and a can and a narrow
jar are taken, held and put down. The rules on measurements decide by the numbers. Needs the physics engine: run with
the Python of old.toml."""
import copy, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
try:
    import mujoco  # noqa: F401
    HAVE = True
except ModuleNotFoundError:
    HAVE = False

CAN = {"name": "can", "shape": "cylinder", "size_mm": [66, 122], "rests": "standing", "weight_g": 350, "friction": 0.6, "from": "side"}
PEG = {"name": "peg", "shape": "cylinder", "size_mm": [22, 45], "rests": "standing", "weight_g": 8, "friction": 0.6, "from": "above"}
JAR = {"name": "narrow jar", "shape": "cylinder", "size_mm": [40, 90], "rests": "standing", "weight_g": 120, "friction": 0.6, "from": "side"}
LID = {"name": "lid", "shape": "cylinder", "size_mm": [74, 14], "rests": "standing", "weight_g": 25, "friction": 0.6, "from": "above"}
BLOCK = {"name": "block", "shape": "cuboid", "size_mm": [120, 60, 40], "weight_g": 200, "friction": 0.6, "from": "above"}


def same(a, b):
    """Two answers, compared number by number."""
    import numpy as np
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if hasattr(a, "__dataclass_fields__"):
        return same(vars(a), vars(b))
    if isinstance(a, np.ndarray):
        return np.array_equal(a, b)
    return a == b


@unittest.skipUnless(HAVE, "the physics engine is not in this Python: use the one in old.toml")
class Grip(unittest.TestCase):
    def test_the_same_question_gets_the_same_answer_and_nothing_given_is_changed(self):
        # grip's own closings: the fingers first, early and with the thumb coming down; the level pinch with the thumb
        # leaning in; the wide grip, sliding to the thing and squeezing
        for thing, ticks in ((CAN, 60), (JAR, 60), (JAR, 260), (PEG, 200), (LID, 150), (LID, 330)):
            self._same(thing, ticks)

    def _same(self, CAN, ticks):
        import numpy as np
        from robot.grip.grip import grip
        from robot.grip import ways
        from robot.senses import senses
        from sim.physics import old as physics
        given = {k: CAN[k] for k in ("shape", "rests", "size_mm", "from", "weight_g")}
        w = physics.World(physics.old_thing(CAN))
        try:
            p0, q0 = w.thing_pose()
            way = ways.way(given, p0.tolist(), q0.tolist())
            w.hand.place(np.array(way["pos"]) - np.array(way["in"]) * way["back_m"], np.array(way["quat"]))
            sense = senses.read(w, 0.01)
            out, note = grip("take", given, sense, {})
            for _ in range(ticks):                       # well into the order: the notebook is no longer empty
                out, note = grip("take", given, sense, note)
            before = copy.deepcopy(note)
            a = grip("take", given, sense, note)
            b = grip("take", given, sense, note)
            self.assertTrue(same(a, b))
            self.assertTrue(same(note, before))
            self.assertFalse(given.get("name"))          # grip is never told a name
        finally:
            w.close()

    def test_a_can_is_taken_held_and_put_down(self):
        from sim.run import run
        r = run(CAN)
        self.assertEqual(r["way"], "side")
        self.assertTrue(r["success"], r["why"])

    def test_a_narrow_jar_is_taken_with_the_fingers_first(self):
        from sim.run import run
        r = run(JAR)                                     # a thing that is not in the designed set
        self.assertIn("fingers first", r["plain"])
        self.assertTrue(r["success"], r["why"])

    def test_the_rules_go_by_the_measurements(self):
        from robot.grip import ways
        thing = lambda shape, size, g, rests="standing": {"shape": shape, "size_mm": size, "weight_g": g, "rests": rests, "from": "side"}
        self.assertTrue(ways.narrow(thing("cylinder", [36, 85], 100)))
        self.assertTrue(ways.narrow(thing("cuboid", [30, 30, 90], 60)))
        self.assertFalse(ways.narrow(thing("cylinder", [66, 122], 350)))
        self.assertFalse(ways.narrow(thing("cylinder", [36, 85], 100, rests="lying")))
        self.assertTrue(ways.heavy(thing("cylinder", [76, 300], 1200)))
        self.assertFalse(ways.heavy(thing("cylinder", [76, 300], 300)))       # light: the thumb can press its half
        self.assertTrue(ways.heavy(thing("cuboid", [70, 70, 200], 1050)))     # a heavy box too (Hand 3)
        self.assertFalse(ways.heavy(thing("cylinder", [66, 122], 350, rests="lying")))
        self.assertIsNone(ways.squeeze(thing("cylinder", [66, 122], 300)))    # the standard pull
        self.assertGreater(ways.squeeze(thing("cylinder", [76, 300], 700)), ways.squeeze(thing("cylinder", [76, 300], 500)))
        # too wide for the fingers to press it into the palm: the thumb is a wall all the same, the pull stays light
        self.assertTrue(ways.heavy(thing("cylinder", [90, 240], 1000)))
        self.assertLess(ways.squeeze(thing("cylinder", [90, 240], 1000)), ways.squeeze(thing("cylinder", [76, 300], 500)))
        # a box that sticks out past the fingers is pressed harder, one that does not is not
        self.assertEqual(ways.box_turn(thing("cuboid", [85, 45, 260], 520), 90.0), 1.0)
        self.assertAlmostEqual(ways.box_turn(thing("cuboid", [190, 60, 280], 400), 90.0), 2.87, places=1)

    def test_a_box_stands_in_the_hand_by_its_side_between_thumb_and_fingers(self):
        from robot.grip import ways
        box = lambda size, g=300: {"shape": "cuboid", "size_mm": size, "weight_g": g, "from": "side"}
        self.assertEqual(ways.box_sides(box([85, 45, 260]), 90.0), (85.0, 45.0))      # sticks 85 out of the palm, 45 across
        self.assertAlmostEqual(ways.box_place_m(box([85, 45, 260]), 90.0), -0.017)   # 17 mm nearer the wrist than a round thing
        self.assertEqual(ways.box_place_m(box([70, 70, 200]), 0.0), 0.0)             # a square one: as a round thing
        self.assertTrue(ways.wide_box(box([70, 70, 120]), 0.0))                      # wider than stands square in the hand
        self.assertFalse(ways.wide_box(box([85, 45, 260]), 90.0))
        self.assertFalse(ways.wide_box(thing := {"shape": "cylinder", "size_mm": [70, 120], "weight_g": 100, "rests": "standing", "from": "side"}, 0.0))
        w = ways.way(box([85, 45, 260], 520), [0.0, 0.0, 0.13], [1.0, 0.0, 0.0, 0.0])
        self.assertAlmostEqual(abs(w["in"][0]), 1.0)                                 # taken across its narrower side

    def test_a_small_thing_is_pinched_from_above_with_the_palm_level(self):
        from robot.grip import ways
        from sim.run import run
        thing = lambda shape, size, g: {"shape": shape, "size_mm": size, "weight_g": g, "rests": "standing", "from": "above"}
        self.assertTrue(ways.level_pinch(thing("cylinder", [24, 40], 5), 24.0, 40.0, False))
        self.assertFalse(ways.level_pinch(thing("cylinder", [70, 40], 5), 70.0, 40.0, False))       # wider than the hand opens for it
        self.assertFalse(ways.level_pinch(thing("cylinder", [24, 40], 5000), 24.0, 40.0, False))   # heavier than the thumb presses for
        # a disc standing on its rim is pinched across its flat faces; a cylinder lying that is longer than that is not a disc
        lying = lambda size: {"shape": "cylinder", "size_mm": size, "weight_g": 100, "rests": "lying", "from": "above"}
        self.assertTrue(ways.disc(lying([100, 45])))
        self.assertFalse(ways.disc(lying([66, 122])))
        # a thicker round thing lying down is taken with straight fingers at their stop; a low one is not (the thumb's
        # point would be over its middle): it gets the low thing's shape, the fingers short of their stop
        self.assertEqual(ways.level_or_low(lying([28, 180]), 28.0, 28.0, True)["base"], 1.0)
        self.assertLess(ways.level_or_low(lying([15, 130]), 15.0, 15.0, True)["base"], 1.0)
        s = ways.level_shape(24.0, 40.0)
        self.assertGreaterEqual(s["lift_deg"], ways.numbers()["level"]["lift_min_deg"])     # the thumb leans in no further than it may
        self.assertGreater(s["opens_mm"], 4.0)           # … and the hand comes in open on both sides
        r = run(PEG)                                     # a thing that is not in the designed set
        self.assertIn("fingers straight down", r["plain"])
        self.assertTrue(r["success"], r["why"])

    def test_a_low_thing_lying_down_is_pinched_with_curled_fingertips_that_squeeze(self):
        from robot.grip import ways
        from sim.run import run
        pen = {"name": "pen", "shape": "cylinder", "size_mm": [14, 140], "weight_g": 12, "rests": "lying", "from": "above"}
        s = ways.low_shape(pen, 14.0, 14.0, True)
        self.assertGreater(s["curl"], 0.0)                       # the fingertips curl in to meet the thumb's tip …
        self.assertLess(abs(s["thumb_mm"] - s["fingers_mm"]), 1.5)    # … and the two points are level, pressed
        self.assertLess(abs(s["below_mm"]), 1.0)                 # … and so are the two sides' ends
        self.assertLessEqual(s["thumb_mm"], 14.0 / 2.0 + ways.numbers()["level"]["over_mm"])    # not over its middle
        # out of reach: lower than the thumb's point gets
        self.assertIsNone(ways.low_shape({**pen, "size_mm": [6, 230]}, 6.0, 6.0, True))
        w = ways.way(pen, [0.0, 0.0, 0.007], [0.7071068, 0.0, 0.7071068, 0.0])
        self.assertEqual(w["fn"]["kind"], "Span")                # the fingers squeeze by their string, the thumb stands
        r = run(pen)                                             # a thing that is not in the designed set
        self.assertIn("curled", r["plain"])
        self.assertTrue(r["success"], r["why"])

    def test_one_of_the_lowest_things_is_tried_with_the_very_ends_the_hand_tilted(self):
        from robot.grip import ways
        disc = {"name": "pill", "shape": "sphere", "size_mm": [17, 17, 7], "weight_g": 2, "from": "above"}    # not in the designed set
        n = ways.numbers()["ends"]
        s = ways.ends_shape(disc, 17.0, 7.0, True)
        self.assertGreater(s["tilt_deg"], 0.0)                   # the hand tilts, its wrist's side lower …
        self.assertLess(abs(s["below_mm"]), n["level_mm"])       # … until the thumb's end is level with the fingers' ends
        self.assertEqual((s["base"], s["curl"]), (1.0, 0.0))     # the fingers straight at their stop: the rigid wall
        self.assertLessEqual(max(s["slopes_deg"]), n["slope_max_deg"])    # neither press points too far downwards
        self.assertGreater(min(s["slopes_deg"]), 0.0)            # both meet it below their own widest point
        # 3 mm high: a round end 9 to 10 mm thick can only press it too far downwards to hold
        self.assertIsNone(ways.ends_shape({"shape": "cuboid", "size_mm": [70, 19, 3], "weight_g": 3, "from": "above"}, 19.0, 3.0, False))
        # … and a thing as high as the ends are thick is the other pinches'
        self.assertIsNone(ways.ends_shape({**disc, "size_mm": [17, 17, 12]}, 17.0, 12.0, True))
        w = ways.way({k: v for k, v in disc.items() if k != "name"}, [0.0, 0.0, 0.0035], [1.0, 0.0, 0.0, 0.0])
        self.assertIn("very ends", w["plain"])
        self.assertTrue(w["fn"]["state"]["ride"])                # the hand keeps its lowest point at the table by its own joints

    def test_a_wide_thing_is_taken_from_above_between_the_thumb_as_a_post_and_the_fingers(self):
        from robot.grip import ways
        from sim.run import run
        for thing in (LID, BLOCK):                       # things that are not in the designed set
            given = {k: thing[k] for k in ("shape", "rests", "size_mm", "from", "weight_g") if k in thing}
            w = ways.way(given, [0.0, 0.0, thing["size_mm"][-1] / 2000.0], [1.0, 0.0, 0.0, 0.0])
            self.assertEqual(w["fn"]["kind"], "Span")
            self.assertGreater(w["fn"]["state"]["fingers_meet"], w["fn"]["state"]["fingers"])    # the fingers come in open and close to meet it
            self.assertLess(w["fn"]["state"]["fingers_meet"], w["fn"]["state"]["fingers_most"])  # … short of their stop
            r = run(thing)
            self.assertIn("as a post", r["plain"])
            self.assertTrue(r["success"], r["why"])
