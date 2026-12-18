"""The mover's weights fitted to its examples (robot/grip/mover.py), with PyTorch: run by `python sim/mover.py fit`
with this project's .venv Python. Reads data/grip/network/mover/x.npy (what it is asked) and y.npy (what the
function answered) and writes weights.npz as plain arrays (robot/grip/network.py `forward` reads them with numpy).
As sim/fit.py: the yes-or-no answers are counted as they are, 0 or 1, not brought to size.

    argv: [times through] [more examples: files of x and y to teach beside the tables (sim/practice.py) ...]

Nothing random but the seed. On the graphics processor the arithmetic is not the same to the last digit from one
training to the next."""
import sys, tomllib
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
FLAGS = (12, 13, 14, 16)                                 # the yes-or-no answers (robot/grip/network.py `answer`)


def main(argv):
    n = tomllib.loads((ROOT / "robot" / "grip" / "mover.toml").read_text())
    c, net = n["train"], n["net"]
    epochs = int(argv[0]) if argv else c["epochs"]
    path = ROOT / net["folder"]
    x, y = np.load(path / "x.npy"), np.load(path / "y.npy")
    for more in argv[1:]:                                # what the function said beside a mover that led the hand
        with np.load(more) as z:
            x, y = np.concatenate([x, z["x"]]), np.concatenate([y, z["y"]])
        print(f"  with {more}: {len(x)} examples", flush=True)
    torch.manual_seed(net["seed"])
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    norm = {"x_mean": x.mean(0), "x_std": np.maximum(x.std(0), 1e-3), "y_mean": y.mean(0), "y_std": np.maximum(y.std(0), 1e-3)}
    norm["y_mean"][list(FLAGS)], norm["y_std"][list(FLAGS)] = 0.0, 1.0
    xs = torch.from_numpy((x - norm["x_mean"]) / norm["x_std"]).to(dev)
    ys = torch.from_numpy((y - norm["y_mean"]) / norm["y_std"]).to(dev)
    del x, y
    sizes, layers = [xs.shape[1], *net["hidden"], ys.shape[1]], []
    for k, (a, b) in enumerate(zip(sizes[:-1], sizes[1:])):
        layers += [torch.nn.Linear(a, b)] + ([torch.nn.ReLU()] if k < len(sizes) - 2 else [])
    model = torch.nn.Sequential(*layers).to(dev)
    steps = len(xs) // c["batch"]
    opt = torch.optim.Adam(model.parameters(), lr=c["rate"])
    fall = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs * steps, eta_min=c["rate_end"])
    for epoch in range(epochs):
        order, total = torch.randperm(len(xs), device=dev), 0.0
        for i in range(steps):
            idx = order[i * c["batch"]:(i + 1) * c["batch"]]
            loss = ((model(xs[idx]) - ys[idx]) ** 2).mean()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            fall.step()
            total += float(loss.detach()) if i % 50 == 0 else 0.0
        print(f"  time {epoch + 1:3d} of {epochs}: {total / max(1, (steps + 49) // 50):.5f}", flush=True)
    w = {k: v.astype(np.float32) for k, v in norm.items()}
    for k, layer in enumerate(m for m in model if isinstance(m, torch.nn.Linear)):
        w[f"w{k}"], w[f"b{k}"] = layer.weight.detach().cpu().numpy().T.copy(), layer.bias.detach().cpu().numpy().copy()
    np.savez(path / "weights.npz", **w)


if __name__ == "__main__":
    main(sys.argv[1:])
