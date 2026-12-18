"""The groups: every thing lands where the owner's sorting puts it (2026-11-21)."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from sim.world.groups import from_handsim, group, kinds, rules, things    # noqa: E402


def g(shape, size_mm, rests="standing"):
    r = group({"name": "x", "shape": shape, "size_mm": size_mm, "rests": rests})
    return r["shape"], r["form"], r["rests"], r["size"]


class Groups(unittest.TestCase):
    def test_a_thing_gets_its_shape_proportions_rest_and_size(self):
        self.assertEqual(g("cylinder", [44, 220], "lying"), ("Cylinder", "long", "lying", "medium"))          # a cucumber
        self.assertEqual(g("cylinder", [9, 140], "lying"), ("Cylinder", "long", "lying", "very small"))       # a pen
        self.assertEqual(g("cylinder", [76, 300]), ("Cylinder", "long", "standing", "medium"))                # a wine bottle
        self.assertEqual(g("cylinder", [70, 110]), ("Cylinder", "proportional", "standing", "medium"))        # a glass
        self.assertEqual(g("cylinder", [70, 12]), ("Cylinder", "flat", "standing", "medium"))                 # a jar lid
        self.assertEqual(g("cuboid", [190, 14, 8]), ("Cuboid", "long", "lying", "very small"))                # a fork
        self.assertEqual(g("cuboid", [70, 70, 200]), ("Cuboid", "long", "standing", "medium"))                # a milk carton
        self.assertEqual(g("cuboid", [76, 151, 12]), ("Cuboid", "thin", "lying", "medium"))                   # a phone
        self.assertEqual(g("cuboid", [12, 151, 76]), ("Cuboid", "thin", "standing", "medium"))                # … on its edge
        self.assertEqual(g("cuboid", [160, 75, 10]), ("Cuboid", "thin", "lying", "medium"))  # a chocolate bar: long too, thin more
        self.assertEqual(g("cuboid", [120, 90, 60]), ("Cuboid", "proportional", "", "large"))                 # a food box
        self.assertEqual(g("sphere", [72, 72, 72]), ("Sphere", "proportional", "", "medium"))                 # a tomato
        self.assertEqual(g("sphere", [180, 36, 36]), ("Sphere", "long", "", "small"))                         # a banana

    def test_every_combination_is_listed_and_the_sizes_rise(self):
        r = rules()
        self.assertEqual(len(kinds(r)), 14)          # cylinder 3 × 2, cuboid 2 × 2 + 1, sphere 3
        tops = [top for _, top in r["size"]["words"]]
        self.assertTrue(all(t > 0 for t in tops[:-1]) and tops[-1] == 0)
        self.assertEqual(tops[:-1], sorted(tops[:-1]))

    def test_the_designed_things_cover_every_kind_and_have_names_of_their_own(self):
        r, ts = rules(), things()
        have = {(x["shape"], x["form"], x["rests"]) for x in (group(t, r) for t in ts)}
        self.assertEqual(have, {(k["shape"], k["form"], k["rests"]) for k in kinds(r)})
        self.assertEqual(len({t["name"] for t in ts}), len(ts))
        self.assertTrue(all(t["from"] in ("above", "side") for t in ts))

    def test_an_old_thing_reads_as_a_thing_here(self):
        old = from_handsim({"name": "cucumber", "shape": "cylinder", "size_mm": [22, 220], "lying": True})
        self.assertEqual(group(old)["form"], "long")
        self.assertEqual(from_handsim({"name": "egg", "shape": "ellipsoid", "size_mm": [29, 22, 22]})["size_mm"], [58, 44, 44])


if __name__ == "__main__":
    unittest.main()
