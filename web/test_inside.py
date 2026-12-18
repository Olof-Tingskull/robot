"""The page "How it is built" lists every value by hand or from the teaching's layout: the lists must add up to what
the code and the trained networks really take and give."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from web import inside                               # noqa: E402

places = lambda groups: sum(inside.count(groups).values())


class Adds(unittest.TestCase):
    def test_what_the_hand_feels_is_54_numbers(self):
        self.assertEqual(places(inside.feel()), 19 + 5 + 3 + 3 + 3 + 21)

    def test_the_first_network_is_asked_105_values_and_answers_19(self):
        self.assertEqual((places(inside.asked_now()), places(inside.answer())), (105, 19))

    def test_each_network_is_as_wide_as_its_lists(self):
        for m in inside.build():
            for b in m["boxes"]:
                if b.get("size"):                    # (trained on this computer)
                    self.assertEqual((sum(b["in_count"].values()), sum(b["out_count"].values())), (b["size"]["layers"][0], b["size"]["layers"][-1]), b["name"])

    def test_the_notebook_fills_its_row(self):
        note = inside.notebook()
        if note:                                     # (laid out on this computer)
            self.assertEqual(places(note["groups"]), note["places"])

    def test_every_entry_of_the_notebook_has_plain_words(self):
        note = inside.notebook()
        if note:
            self.assertEqual([x["code"] for g in note["groups"] for x in g["values"] if x["name"] == x["code"] or "fn." in x["name"]], [])

    def test_what_the_notebook_holds_is_in_plain_words_and_adds_up(self):
        h = inside.holds()
        if h:                                        # (sim/notebook.py run on this computer)
            import json
            d = json.loads(inside.HOLDS.read_text())
            rows = [r for k in h["kinds"] for r in k["rows"]]
            self.assertEqual([r["code"] for r in rows if not r["name"] or "_" in r["name"] or "fn." in r["name"]], [])
            self.assertEqual(sum(k["numbers"] for k in h["kinds"]), len(d["entries"]) + max(d["settings"].values()))

    def test_no_value_is_shown_by_its_name_in_the_code(self):
        def names(groups):
            for g in groups:
                yield from (x["name"] for x in g["values"])
                yield from names(g["sub"])
        for m in inside.build():
            for b in m["boxes"]:
                self.assertEqual([n for n in names(b["in"] + b["out"]) if "fn." in n or "_" in n or n.startswith("there:")], [], b["name"])

    def test_each_drawing_says_how_much_goes_in(self):
        for m in inside.build():
            self.assertEqual(m["wiring"]["into"], f"{sum(m['boxes'][0]['in_count'].values())} values", m["name"])
            self.assertEqual(len(m["wiring"]["stages"]), len(m["boxes"]), m["name"])

    def test_the_choices_listed_are_the_ones_the_first_network_makes(self):
        import json
        spec = inside.TWIN / "decide.json"
        for m in inside.build():
            if m.get("choices") and spec.exists():
                listed = [x for k in m["choices"]["kinds"] for x in k["values"]]
                self.assertEqual((len(listed), m["choices"]["count"]), (sum(1 for g in json.loads(spec.read_text()) if g["out"] is not None),) * 2, m["name"])
                words = [w for x in listed for w in [x["name"], *x.get("of", [])]]
                self.assertEqual([w for w in words if "fn." in w or "_" in w or w != w.lower() or w.lstrip("-").isdigit()], [], m["name"])   # (never the code's name, word or number for it)


if __name__ == "__main__":
    unittest.main()
