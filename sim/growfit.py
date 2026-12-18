"""A network grown size by size (sim/grow.toml), with PyTorch: run by sim/grow.py with this project's .venv Python.
It reads the taught and the kept-out examples as tables (x.npy, y.npy, xh.npy, yh.npy in the folder given), and for
each size writes the weights as plain arrays (stage_N.npz: robot/grip/network.py `forward` reads them) and, in
curve.json, the miss after every time through the examples.

Growing changes no answer (the owner's idea; in the books: Net2Net, Chen, Goodfellow and Shlens 2015):
    wider     a layer's new nodes get small random incoming weights and outgoing weights of zero;
    deeper    a new last layer whose weights are the identity and whose biases are zero: what comes into it is
              never negative (it comes out of a layer that lets nothing negative through), so it passes it on unchanged.
The miss is printed before and after each growing: it must be the same.

"Until it flattens": when the miss on the taught examples has not fallen by `better` for `patience` times through,
the step is made smaller; when the step is under `rate_end`, the size is done.

Nothing random but the seed. On the graphics processor the arithmetic is not the same to the last digit from one
run to the next."""
import json, sys, tomllib
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
FLAGS = (12, 13, 14, 16)                                 # the yes-or-no answers (robot/grip/network.py `answer`)


def layers_of(sizes, gen):
    """Fresh weights (PyTorch's own way of starting a layer): [(W out×in, b)]."""
    out = []
    for a, b in zip(sizes[:-1], sizes[1:]):
        lim = 1.0 / np.sqrt(a)
        out.append(((torch.rand(b, a, generator=gen) * 2 - 1) * lim, (torch.rand(b, generator=gen) * 2 - 1) * lim))
    return out


def grown(layers, hidden, gen):
    """`layers` made into the sizes `hidden`, answering as before."""
    layers = [(w.clone(), b.clone()) for w, b in layers]
    while len(layers) - 1 < len(hidden):                  # deeper: a new last layer that passes on what it is given
        n = layers[-1][0].shape[1]
        layers.insert(len(layers) - 1, (torch.eye(n), torch.zeros(n)))
    for i, want in enumerate(hidden):                     # wider: new nodes that count for nothing yet
        w, b = layers[i]
        more = want - w.shape[0]
        if more < 0:
            raise ValueError("a layer cannot get narrower")
        if more:
            lim = 1.0 / np.sqrt(w.shape[1])
            layers[i] = (torch.cat([w, (torch.rand(more, w.shape[1], generator=gen) * 2 - 1) * lim]), torch.cat([b, torch.zeros(more)]))
            nw, nb = layers[i + 1]
            layers[i + 1] = (torch.cat([nw, torch.zeros(nw.shape[0], more)], dim=1), nb)
    return layers


def answer(params, x):
    for w, b in params[:-1]:
        x = torch.relu(x @ w.T + b)
    w, b = params[-1]
    return x @ w.T + b


def miss(params, xs, ys):
    with torch.no_grad():
        return float(sum(((answer(params, xs[i:i + 65536]) - ys[i:i + 65536]) ** 2).sum() for i in range(0, len(xs), 65536)) / ys.numel())


def main(argv):
    path, key = Path(argv[0]), argv[1]
    c = tomllib.loads((ROOT / "sim" / "grow.toml").read_text())
    c = {**c["grow"], **(c[key] if key != "grow" else {})}
    x, y, xh, yh = (np.load(path / f"{n}.npy") for n in ("x", "y", "xh", "yh"))
    gen = torch.Generator().manual_seed(c["seed"])
    torch.manual_seed(c["seed"])
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    norm = {"x_mean": x.mean(0), "x_std": np.maximum(x.std(0), 1e-3), "y_mean": y.mean(0), "y_std": np.maximum(y.std(0), 1e-3)}
    # The yes-or-no answers are counted as they are, 0 or 1, not brought to size: "done" is yes on one tick in 440,
    # and brought to size (divided by its spread, 0.047) a miss on it counted 450 times a miss on a motor: nine
    # tenths of the whole miss was that one answer (found 2026-12-03, in this file's first run).
    norm["y_mean"][list(FLAGS)], norm["y_std"][list(FLAGS)] = 0.0, 1.0
    put = lambda a, m, s: torch.from_numpy(((a - norm[m]) / norm[s]).astype(np.float32)).to(dev)
    xs, ys, xhs, yhs = put(x, "x_mean", "x_std"), put(y, "y_mean", "y_std"), put(xh, "x_mean", "x_std"), put(yh, "y_mean", "y_std")
    steps, curve, layers = len(xs) // c["batch"], [], None
    for k, hidden in enumerate(c["stages"], 1):
        if layers is None:
            layers = layers_of([x.shape[1], *hidden, y.shape[1]], gen)
            params = [(w.to(dev).requires_grad_(), b.to(dev).requires_grad_()) for w, b in layers]
        else:
            before = miss(params, xs, ys)
            layers = grown([(w.detach().cpu(), b.detach().cpu()) for w, b in params], hidden, gen)
            params = [(w.to(dev).requires_grad_(), b.to(dev).requires_grad_()) for w, b in layers]
            print(f"grown to {hidden}: the miss was {before:.6f}, and is {miss(params, xs, ys):.6f} (the same answers)", flush=True)
        rate = c["rate"] if k == 1 else c["rate_grown"]
        opt = torch.optim.Adam([p for wb in params for p in wb], lr=rate)
        best, since, times = float("inf"), 0, []
        for epoch in range(c["most"]):
            order, total = torch.randperm(len(xs), device=dev), torch.zeros((), device=dev)
            for i in range(steps):
                idx = order[i * c["batch"]:(i + 1) * c["batch"]]
                loss = ((answer(params, xs[idx]) - ys[idx]) ** 2).mean()
                opt.zero_grad(set_to_none=True)
                loss.backward()
                opt.step()
                total += loss.detach()
            now = float(total) / steps
            times.append({"taught": round(now, 7), "kept_out": round(miss(params, xhs, yhs), 7), "rate": rate})
            print(f"  size {k} {hidden}  time {epoch + 1:3d}: taught {now:.6f}  kept out {times[-1]['kept_out']:.6f}  step {rate:g}", flush=True)
            if now < best * (1.0 - c["better"]):
                best, since = now, 0
            else:
                since += 1
                if since >= c["patience"]:
                    rate, since = rate * c["fall"], 0
                    if rate < c["rate_end"]:
                        break
                    for g in opt.param_groups:
                        g["lr"] = rate
        w = {n: v.astype(np.float32) for n, v in norm.items()}
        for i, (wt, b) in enumerate(params):
            w[f"w{i}"], w[f"b{i}"] = wt.detach().cpu().numpy().T.copy(), b.detach().cpu().numpy().copy()
        np.savez(path / f"stage_{k}.npz", **w)
        curve.append({"stage": k, "layers": hidden, "weights": int(sum(wt.numel() + b.numel() for wt, b in params)),
                      "flat": len(times) < c["most"], "times": times})
        (path / "curve.json").write_text(json.dumps(curve))


if __name__ == "__main__":
    main(sys.argv[1:])
