"""The fitting of the network that answers the notebook too (robot/grip/twin.py), with PyTorch: run by
`python sim/twin.py fit` with this project's .venv Python. It reads the tables sim/twin.py wrote (x.npy: what was
asked, the notebook as it came in last; y.npy: what the motors and the wrist were told, then how the notebook
changed) and writes the weights as plain arrays (robot/grip/network.py `forward` reads them).

What the motors are told is brought to size as in sim/fit.py (the yes-or-no answers counted as they are). A change
in the notebook is counted in the entry's own size (layout.json `scale`; a yes-or-no or a counted entry as it is),
and nothing is taken off it: no change is the answer nought.

Two networks are fitted, of the same size. The first (weights.npz) decides: of every entry of the notebook that is
a word, a yes-or-no or one of a few values, and of every clock, it says which of its choices it is after this tick
(robot/grip/decide.py lays the choices out; decide.json). The second (weights2.npz) is asked the same and, besides,
those decided entries as they are after this tick (in the teaching: grip's own), and answers the motors, the wrist
and the notebook's numbers. Why two: at a tick where grip changes step, one network alone half changes (it answers
the mean of changing and not changing); its words are rounded one way or the other, and its numbers were left
halfway: a clock half reset under a step that had not changed (the first try in grip's place, 2026-12-03: it stood
in its first step for 155 ticks, then went to its last). Asked after the decision, the numbers follow the decision.

How the first is taught (the owner, 2026-12-03, evening: a man told he is wholly wrong for coming a second late
learns only to stay away). A choice changes on one tick in hundreds, and taught "how does the entry change" the
network learnt "it does not": it never said the fingers had met the thing. So: it is taught which choice it is, not
the change; half of every batch is moments where some choice changes, and a miss there counts more ([decide] in
twin.toml); a change made up to `early` ticks before grip makes it is not counted as a miss; and one made late is
taught as right by the late moments (grip itself asked a few ticks after a change its notebook missed).

    argv: [first | second] [times through]

Nothing random but the seed. On the graphics processor the arithmetic is not the same to the last digit from one
training to the next."""
import json, sys, tomllib
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from robot.grip import decide as D                       # noqa: E402  (plain numpy: this Python has no physics engine)

FLAGS = (12, 13, 14, 16)                                 # the yes-or-no answers (robot/grip/network.py `answer`)
ANSWER = 19


def fitted(x, y, norm, c, net, epochs, lens, dev, name):
    torch.manual_seed(net["seed"])
    xs = torch.from_numpy((x - norm["x_mean"]) / norm["x_std"]).to(dev)
    ys = torch.from_numpy((y - norm["y_mean"]) / norm["y_std"]).to(dev)
    first = np.zeros(len(x), np.float32)
    first[np.concatenate([[0], np.cumsum(lens)[:-1]])] = 1.0          # the first tick of each try: the plan is made in it
    row_w = 1.0 + (c["first_weight"] - 1.0) * first
    row_w[int(lens.sum()):] = c["late_weight"]
    row_w = torch.from_numpy(row_w.astype(np.float32)).to(dev)
    col_w = torch.cat([torch.full((ANSWER,), 1.0 / ANSWER), torch.full((y.shape[1] - ANSWER,), c["note_weight"] / (y.shape[1] - ANSWER))])
    col_w[[ANSWER + i for i in c["clocks"]]] = 0.0                    # (a clock's change is said as one of four things, further on in the answer)
    col_w = col_w.to(dev)
    model = layered([x.shape[1], *net["hidden"], y.shape[1]]).to(dev)
    steps = len(xs) // c["batch"]
    opt = torch.optim.Adam(model.parameters(), lr=c["rate"])
    fall = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs * steps, eta_min=c["rate_end"])
    curve = []
    for epoch in range(epochs):
        order, motors, notebook = torch.randperm(len(xs), device=dev), torch.zeros((), device=dev), torch.zeros((), device=dev)
        for i in range(steps):
            idx = order[i * c["batch"]:(i + 1) * c["batch"]]
            d2 = (model(xs[idx]) - ys[idx]) ** 2
            loss = ((d2 * col_w).sum(1) * row_w[idx]).mean()
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            fall.step()
            motors += d2[:, :ANSWER].mean().detach()
            notebook += d2[:, ANSWER:].mean().detach()
        curve.append([round(float(motors) / steps, 7), round(float(notebook) / steps, 7)])
        print(f"  {name}  time {epoch + 1:3d} of {epochs}: the motors {curve[-1][0]:.6f}  the notebook {curve[-1][1]:.6f}", flush=True)
    return plain(model, norm), curve


def layered(sizes):
    layers = []
    for k, (a, b) in enumerate(zip(sizes[:-1], sizes[1:])):
        layers += [torch.nn.Linear(a, b)] + ([torch.nn.ReLU()] if k < len(sizes) - 2 else [])
    return torch.nn.Sequential(*layers)


def plain(model, norm):
    """The weights as plain arrays (robot/grip/network.py `forward` reads them)."""
    w = dict(norm)
    for k, layer in enumerate(m for m in model if isinstance(m, torch.nn.Linear)):
        w[f"w{k}"], w[f"b{k}"] = layer.weight.detach().cpu().numpy().T.copy(), layer.bias.detach().cpu().numpy().copy()
    return w


def choosing(x, y, lens, lay, norm, c, d, net, epochs, dev):
    """The first network: which choice every decided entry of the notebook is after this tick. -> (weights, the
    choices' layout, the curve)."""
    torch.manual_seed(net["seed"])
    R, main = len(lay["names"]), int(lens.sum())
    before = x[:, -R:]
    spec = D.laid(lay, before, before + y[:, ANSWER:ANSWER + R])
    was, to = D.classes(spec, before, before + y[:, ANSWER:ANSWER + R], y[:, ANSWER + R:])
    asked = [j for j, g in enumerate(spec) if g["out"] is not None]
    # Where a choice changes: a word or a value is another than it came in; a clock does another thing than the tick
    # before (the late moments are all such: grip was asked them because something had just changed).
    new = np.ones(main, bool)
    new[1:] = np.repeat(np.arange(len(lens)), lens)[1:] != np.repeat(np.arange(len(lens)), lens)[:-1]
    change = to != was
    for j, g in enumerate(spec):
        if g["kind"] == "clock":
            change[:, j] = True
            change[1:main, j] = new[1:] | (to[1:main, j] != to[:main - 1, j])
    weight = np.where(change, d["change_weight"], 1.0).astype(np.float32)
    for k in range(1, d["early"] + 1):                   # the ticks just before a change: saying it already is not a miss
        soon = np.zeros((main, len(spec)), bool)
        soon[:main - k] = change[k:main] & ~new[k:, None]
        for i in range(1, k):                            # (not across the start of the next try)
            soon[:main - k] &= ~new[i:main - k + i, None]
        weight[:main][soon & ~change[:main]] = 0.0
    events = np.flatnonzero(change[:, asked].any(1))
    print(f"  the choices: {len(asked)} asked ({D.width(spec)} numbers answered), {len(spec) - len(asked)} that are always the same; "
          f"moments where one changes: {len(events)} of {len(x)}", flush=True)
    xs = torch.from_numpy((x - norm["x_mean"]) / norm["x_std"]).to(dev)
    most = max(spec[j]["n"] for j in asked)             # each choice's numbers, side by side: (choices, the most a choice has)
    where = np.full((len(asked), most), D.width(spec))  # … a choice with fewer is filled up from one more column that never wins
    for a, j in enumerate(asked):
        where[a, :spec[j]["n"]] = spec[j]["out"] + np.arange(spec[j]["n"])
    where = torch.from_numpy(where).to(dev)
    to_t = torch.from_numpy(to[:, asked].astype(np.int64)).to(dev)
    w_t, ch_t = torch.from_numpy(weight[:, asked]).to(dev), torch.from_numpy(change[:, asked]).to(dev)
    ev = torch.from_numpy(events).to(dev)
    model = layered([x.shape[1], *net["hidden"], D.width(spec)]).to(dev)
    steps, some = len(xs) // c["batch"], int(c["batch"] * d["events_share"])
    opt = torch.optim.Adam(model.parameters(), lr=c["rate"])
    fall = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs * steps, eta_min=c["rate_end"])
    curve = []
    for epoch in range(epochs):
        cost, right, of, right_ch, of_ch = (torch.zeros((), device=dev) for _ in range(5))
        for step in range(steps):
            idx = torch.cat([torch.randint(len(xs), (c["batch"] - some,), device=dev), ev[torch.randint(len(ev), (some,), device=dev)]])
            v = model(xs[idx])
            v = torch.cat([v, torch.full((len(v), 1), -1e9, device=dev)], 1)[:, where]      # (rows, choices, numbers)
            mine = v.gather(2, to_t[idx][:, :, None])[:, :, 0]                               # the number of the choice grip made
            w = w_t[idx]
            loss = ((torch.logsumexp(v, 2) - mine) * w).sum(1).mean() / len(asked)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            fall.step()
            cost += loss.detach()
            if step % 10 == 0:                           # (how many it has right, looked at now and then: for the eye only)
                ok, counted, ch = v.detach().argmax(2) == to_t[idx], w > 0, ch_t[idx]
                right, of = right + (ok & counted & ~ch).sum(), of + (counted & ~ch).sum()
                right_ch, of_ch = right_ch + (ok & ch).sum(), of_ch + ch.sum()
        curve.append([round(float(cost) / steps, 7), round(1.0 - float(right) / float(of), 7), round(1.0 - float(right_ch) / float(of_ch), 7)])
        print(f"  first   time {epoch + 1:3d} of {epochs}: the cost {curve[-1][0]:.6f}  choices missed where nothing changes {curve[-1][1]:.5f}, "
              f"where one changes {curve[-1][2]:.5f}", flush=True)
    norm = {**norm, "y_mean": np.zeros(D.width(spec), np.float32), "y_std": np.ones(D.width(spec), np.float32)}
    return plain(model, norm), spec, curve


def main(argv):
    n = tomllib.loads((ROOT / "robot" / "grip" / "twin.toml").read_text())
    c, net = {**n["train"], "late_weight": n["late"]["weight"]}, n["net"]
    which = argv.pop(0) if argv and argv[0] in ("first", "second") else "both"
    epochs = int(argv[0]) if argv else c["epochs"]
    path = ROOT / net["folder"]
    lay = json.loads((path / "layout.json").read_text())
    c["clocks"], R = lay["clocks"], len(lay["names"])
    x, y, lens = np.load(path / "x.npy"), np.load(path / "y.npy"), np.load(path / "len.npy")
    # the moments it came to when it led (sim/twinteach.py): those of the last few turns ([teach] `turns_kept`: a
    # night of turns is more than this computer's memory holds, and the oldest are of the network it no longer is)
    for f in sorted(path.glob("x_turn*.npy"), key=lambda f: int(f.stem[len("x_turn"):]))[-n["teach"]["turns_kept"]:]:
        k = f.stem[len("x_turn"):]
        x, y = np.concatenate([x, np.load(f)]), np.concatenate([y, np.load(path / f"y_turn{k}.npy")])
        lens = np.concatenate([lens, np.load(path / f"len_turn{k}.npy")])
    x_late, y_late = np.load(path / "x_late.npy"), np.load(path / "y_late.npy")     # the moments just after a missed change (sim/twin.py)
    x, y = np.concatenate([x, x_late]), np.concatenate([y, y_late])
    dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    norm = {"x_mean": x.mean(0), "x_std": np.maximum(x.std(0), 1e-3),
            "y_mean": np.concatenate([y[:, :ANSWER].mean(0), np.zeros(y.shape[1] - ANSWER, np.float32)]),
            "y_std": np.concatenate([np.maximum(y[:, :ANSWER].std(0), 1e-3), np.asarray(lay["scale"], np.float32),
                                     np.ones(y.shape[1] - ANSWER - R, np.float32)])}
    norm["y_mean"][list(FLAGS)], norm["y_std"][list(FLAGS)] = 0.0, 1.0
    norm = {k: v.astype(np.float32) for k, v in norm.items()}
    curves = json.loads((path / "curve.json").read_text()) if (path / "curve.json").exists() else {}
    curves["layers"] = net["hidden"]
    if which in ("first", "both"):
        first, spec, curves["choices"] = choosing(x, y, lens, lay, norm, c, n["decide"], net, epochs, dev)
        np.savez(path / "weights.npz", **first)
        (path / "decide.json").write_text(json.dumps(spec))
    if which in ("second", "both"):
        decided = np.asarray(lay["decided"], int)                     # the entries that are yes or no, counted, or a word
        after = (x[:, -R:] + y[:, ANSWER:ANSWER + R])[:, decided]     # … as they are after this tick
        x2 = np.concatenate([x, after], 1)
        norm2 = {**norm, "x_mean": x2.mean(0).astype(np.float32), "x_std": np.maximum(x2.std(0), 1e-3).astype(np.float32)}
        second, curves["times_second"] = fitted(x2, y, norm2, c, net, epochs, lens, dev, "second")
        np.savez(path / "weights2.npz", **second)
    (path / "curve.json").write_text(json.dumps(curves))


if __name__ == "__main__":
    main(sys.argv[1:])
