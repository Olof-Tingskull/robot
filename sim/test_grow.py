"""Growing a network changes none of its answers (sim/growfit.py `grown`). Needs PyTorch: run with this project's own
.venv (`.venv/bin/python -m unittest sim.test_grow`); skipped by the simulation's Python, which has none."""
import unittest

try:
    import torch
    from sim import growfit as G
except ModuleNotFoundError:
    torch = None


@unittest.skipIf(torch is None, "needs the Python that has PyTorch (.venv)")
class Grown(unittest.TestCase):
    def test_wider_and_deeper_answer_as_before(self):
        gen = torch.Generator().manual_seed(4)
        layers = G.layers_of([7, 5, 6, 3], gen)
        x = torch.randn(50, 7, generator=gen)
        before = G.answer(layers, x)
        for hidden in ([9, 6], [9, 6, 6], [12, 10, 8], [12, 10, 8, 8]):
            layers = G.grown(layers, hidden, gen)
            self.assertEqual([w.shape[0] for w, _ in layers[:-1]], hidden)
            self.assertLess(float((G.answer(layers, x) - before).abs().max()), 1e-5)

    def test_a_layer_cannot_get_narrower(self):
        gen = torch.Generator().manual_seed(4)
        with self.assertRaises(ValueError):
            G.grown(G.layers_of([7, 5, 6, 3], gen), [4, 6], gen)


if __name__ == "__main__":
    unittest.main()
