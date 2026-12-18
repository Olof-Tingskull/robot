"""The mover (robot/grip/mover.py; the owner, 2026-12-04: "Yes, the mover"): its teaching, from the function's own
recorded tries, and its tries in charge of the hand while the function still decides the steps.

    python sim/mover.py tables     its examples, from robot/grip/twin.py's tables (data/grip/network/twin/x.npy, y.npy:
                                   `python sim/twin.py tables`): the notebook as it went out of each tick, without what
                                   the function told the hand, and the function's answer of the tick before. A minute.
    python sim/mover.py same       one recorded try asked again tick by tick, the row made from the function's live
                                   notebook as robot/grip/mover.py makes it, against the row in the tables (they must agree)
    python sim/mover.py fit        the fitting, by PyTorch (sim/moverfit.py, with this project's .venv). A few minutes.
    python sim/mover.py off        how far its answers are from the function's, on the tries taught and the tries kept out
    python sim/mover.py try [things] [--workers N]   every thing's 14 tries with it moving the hand
    python sim/mover.py beside "dice" [try]          one try, the mover in charge, its answer and the function's side by side

Everything is written to data/grip/network/mover/ (robot/grip/mover.toml `folder`). Nothing random but the seed."""
import json, os, subprocess, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import mujoco  # noqa: F401
except ModuleNotFoundError:
    py = tomllib.loads((ROOT / "old.toml").read_text())["handsim"]["python"]
    os.execv(py, [py, *sys.argv])

from multiprocessing import get_context                  # noqa: E402

import numpy as np                                       # noqa: E402

from robot.grip import mover as M                        # noqa: E402
from robot.grip import network as N                      # noqa: E402
from robot.grip import twin as T                         # noqa: E402

A = M.ANSWER


def after_rows(x, y):
    """Of the twin's table: the notebook as it went out of each tick (as it came in, and how it changed), with its
    clocks written out in twos again."""
    lay, bits = T.layout(), T.numbers()["note"]["clock_digits"]
    R = len(lay["names"])
    after = x[:, -R:] + y[:, A:A + R]
    count = np.clip(np.round(after[:, lay["clocks"]]), 0, 2 ** bits - 1).astype(int)
    digits = ((count[:, :, None] >> np.arange(bits)) & 1).astype(np.float32).reshape(len(x), -1)
    return after, digits


def mats(q):
    """Turns (w, x, y, z), one a row, as matrices."""
    q = np.asarray(q, np.float64)
    q = q / np.linalg.norm(q, axis=1, keepdims=True)
    w, a, b, c = q.T
    return np.stack([np.stack([1 - 2 * (b * b + c * c), 2 * (a * b - c * w), 2 * (a * c + b * w)], -1),
                     np.stack([2 * (a * b + c * w), 1 - 2 * (a * a + c * c), 2 * (b * c - a * w)], -1),
                     np.stack([2 * (a * c - b * w), 2 * (b * c + a * w), 1 - 2 * (a * a + b * b)], -1)], 1)


def seen_turns(key):
    """How the thing was turned when it was first seen, for every tick of the tables (one try after another)."""
    from sim.twin import EXAMPLES, _first
    held = N.numbers()["train"]["held_tries"]
    files = [f for f in sorted(EXAMPLES.glob("*.npz")) if (int(f.stem.rsplit("__", 1)[1]) in held) == (key == "h")]
    return [list(_first(f)[1]) for f in files]


def shifted(x, y, lens, key):
    """The same ticks with the hand a few millimetres off where the function put it (and where it was told to be,
    with it): the function's answer is the same place to go (it steers by its own plan and reads where the hand was
    told to be only as an order begins), so the step there is answered from the shifted place, no longer than the
    wrist may go in a tick. What the hand feels is left as it was (a guess: true in the air, not quite in touch)."""
    c, s = M.numbers()["shift"], N.numbers()["scale"]
    rng = np.random.default_rng(c["seed"])
    n = len(x)
    d = rng.normal(0.0, c["small_mm"], (n, 3))
    far = rng.random(n) < 0.5
    v = rng.normal(0.0, 1.0, (far.sum(), 3))
    d[far] = v / np.linalg.norm(v, axis=1, keepdims=True) * (c["large_mm"] * rng.random(far.sum()) ** (1 / 3))[:, None]
    d *= 0.001                                           # (m)
    first = np.zeros(n, bool)                            # the first tick of each order: the function reads where the hand is told to be
    first[1:] = (x[1:, :3] != x[:-1, :3]).any(1)
    first[np.concatenate([[0], np.cumsum(lens)[:-1]])] = True
    d[first] = 0.0
    # only where the function's place for the wrist can be worked out from what the mover is told: on a path (its
    # start, end, clock and length are in the notebook). Elsewhere it is also moved by the closing's own small offset,
    # which is part of the function's answer: shifted there, the mover could not tell a shift from an offset, and taught
    # such moments (2026-12-05) it copied even the ordinary ones five times less finely.
    lay = T.layout()
    on_path = x[:, x.shape[1] - len(lay["names"]) + lay["names"].index(next(k for k in lay["names"] if k.startswith("there: path.p0")))] > 0.5
    if not M.numbers()["net"]["wrist_told"]:
        d[~on_path] = 0.0
    else:
        on_path = np.ones(n, bool)
    r0 = mats(np.repeat(np.array(seen_turns(key)), lens, axis=0))
    rh, rg = mats(x[:, 105:109]), mats(x[:, 109:113])    # robot/grip/twin.py `asked`: how the hand is turned, how it was told to be
    x, y = x.copy(), y.copy()
    x[:, 14:17] -= np.einsum("nji,nj->ni", rh, d) / s["near_m"]        # the thing as the hand sees it (network.asked)
    x[:, 23:26] += np.einsum("nji,nj->ni", r0, d) / s["near_m"]        # the hand from where the thing was first seen
    x[:, 35] += d[:, 2] / s["height_m"]                                 # the hand's height
    x[:, 117:120] += d / s["near_m"]                                    # where it was told to be, from where the thing was first seen
    moves = y[:, 12] >= 0.5
    step = y[:, 6:9] - np.einsum("nji,nj->ni", rg, d) / s["step_m"]
    top = N._tops()[0]
    size = np.linalg.norm(step, axis=1, keepdims=True)
    step = np.where(size > top, step * top / np.maximum(size, 1e-12), step)
    y[moves, 6:9] = step[moves]
    return x[on_path & ~first], y[on_path & ~first]


def table(key, shift=False):
    lay = T.layout()
    R, D = len(lay["names"]), len(lay["clocks"]) * T.numbers()["note"]["clock_digits"]
    x, y, lens = (np.load(T.folder() / f"{n}{key}.npy") for n in ("x", "y", "len"))
    after, digits = after_rows(x, y)
    x[:, -R:], x[:, -R - D:-R] = after, digits
    del after
    last = np.zeros((len(x), A), np.float32)             # the answer of the tick before, in the same try (none at its first)
    last[1:] = y[:-1, :A]
    last[np.concatenate([[0], np.cumsum(lens)[:-1]])] = 0.0
    ys = [y[:, :A]]
    if shift:
        keep_ = None
        x2, y2 = shifted(x, y[:, :A], lens, key)
        lay_ = T.layout()
        on = (x[:, x.shape[1] - len(lay_["names"]) + lay_["names"].index(next(k for k in lay_["names"] if k.startswith("there: path.p0")))] > 0.5) | M.numbers()["net"]["wrist_told"]
        first = np.zeros(len(x), bool)
        first[1:] = (x[1:, :3] != x[:-1, :3]).any(1)
        first[np.concatenate([[0], np.cumsum(lens)[:-1]])] = True
        x, ys = np.concatenate([x, x2]), ys + [y2]
        last = np.concatenate([last, last[on & ~first]])
        del x2
    xm = np.concatenate([x[:, M.keep(x.shape[1])], M.near(x)] + ([last] if M.numbers()["net"]["last"] else []), 1)
    return xm.astype(np.float32), np.ascontiguousarray(np.concatenate(ys)).astype(np.float32), lens


def tables():
    M.folder().mkdir(parents=True, exist_ok=True)
    copies = M.numbers()["shift"]["copies"]
    for key, name in (("", "taught"), ("h", "kept out")):
        xm, ym, lens = table(key, shift=bool(copies) and key == "")
        np.save(M.folder() / f"x{key}.npy", xm)
        np.save(M.folder() / f"y{key}.npy", ym)
        np.save(M.folder() / f"len{key}.npy", lens)
        print(f"{name}: {len(xm)} ticks of {len(lens)} tries; asked {xm.shape[1]} numbers, answers {ym.shape[1]}")
    print(f"not told (what the function told the hand): {len(M.told())} places of the notebook's {len(T.layout()['names'])}")


def same(name="salt_shaker__00.npz"):
    """The row the live mover makes from the function's notebook, against the tables' row, tick by tick."""
    from robot.grip.grip import grip
    from sim.twin import _first, sense_of
    path = ROOT / "data" / "grip" / "examples" / name
    with np.load(path) as z:
        ticks, given = z["ticks"], json.loads(str(z["given"]))
    seen0 = _first(path)
    with np.load(T.folder() / "rows" / name) as z:
        x, y, main = z["x"], z["y"], int(z["main"])
    lay = T.layout()
    want = (x[:main, -len(lay["names"]):] + y[:main, A:A + len(lay["names"])])
    note, worst, words = {}, 0.0, 0
    for k, row in enumerate(ticks):
        _, note = grip(N.ORDERS[int(row[0])], given, sense_of(row), note)
        got = M.row_of(note, np.asarray(seen0[0], float))
        worst = max(worst, float(np.abs(got[:lay["numbers"]] - want[k, :lay["numbers"]]).max()))
        words += int((got[lay["numbers"]:] != want[k, lay["numbers"]:]).any())
    print(f"{name}: {len(ticks)} ticks; numbers off by at most {worst:.2e} (in the row's own sizes); ticks with a word or yes-or-no not the same: {words}")


def fit(argv):
    py = ROOT / N.numbers()["train"]["python"]
    subprocess.run([str(py), str(ROOT / "sim" / "moverfit.py"), *argv], check=True)


def off():
    from sim.train import FLAGS, PARTS
    w, res = M.weights(), {}
    forward = lambda x: np.concatenate([N.forward(w, x[i:i + 32768]) for i in range(0, len(x), 32768)])
    for key, name in (("", "taught"), ("h", "kept_out")):
        x, y, lens = (np.load(M.folder() / f"{n}{key}.npy") for n in ("x", "y", "len"))
        p = forward(x)
        r = {"ticks": int(len(x)), "tries": int(len(lens)), "parts": [], "flags": []}
        for what, cols, unit, per in PARTS:
            d = (p[:, cols] - y[:, cols]) * per
            r["parts"].append({"what": what, "unit": unit, "typical": round(float(np.sqrt((d ** 2).mean())), 5),
                               "worst_in_100": round(float(np.percentile(np.abs(d), 99)), 5)})
        for what, col in FLAGS:
            r["flags"].append({"what": what, "right": round(float(((p[:, col] >= 0.5) == (y[:, col] >= 0.5)).mean()), 5)})
        # where the miss sits: within five ticks of a sudden change in the function's own answer (a new step)
        jump = np.zeros(len(y), bool)
        big = np.abs(np.diff(y[:, :3], axis=0)).max(1) > 0.02
        for s in range(-5, 6):
            idx = np.nonzero(big)[0] + 1 + s
            jump[idx[(idx >= 0) & (idx < len(y))]] = True
        m = ((p[:, :3] - y[:, :3]) ** 2).sum(1)
        r["strings_miss_near_a_jump"] = round(float(m[jump].sum() / m.sum()), 3)
        res[name] = r
        print(name, json.dumps(r, indent=1))
    (M.folder() / "off.json").write_text(json.dumps(res, indent=1))


def beside(name, k=0):
    """One try with the mover in charge, its answer and the function's side by side, a line at every change of step
    and every quarter second: which step, the strings, the wrist's step (mm, in the hand's directions), the stop's
    pull, what the pads feel, how high the hand and the thing are."""
    import sim.run as R
    from robot.grip.grip import grip
    from sim.examples import tries
    from sim.world.groups import between, things
    c = tomllib.loads((ROOT / "sim" / "run.toml").read_text())
    away, place = tries(c)[int(k)]
    lines = []

    def both(order, given, sense, note):
        fn_out, _ = grip(order, given, sense, {key: v for key, v in note.items() if key != "mover"})
        out, note2 = M.mover(order, given, sense, note)
        lines.append((order, note2.get("step"), N.answer(fn_out, sense), N.answer(out, sense), float(np.sum(sense["feel"].pads)),
                      sense["hand"][0][2], sense["thing"][0][2]))
        return out, note2
    R.grip = both
    thing = next(t for t in [*things(), *between()] if t["name"] == name)
    r = R.run(thing, away, place)
    print(f"{name}, try {k}: {'passes' if r['success'] else r['why']}")
    was = None
    for i, (order, step, a, b, pads, hz, tz) in enumerate(lines):
        if (order, step) != was or i % 25 == 0:
            print(f"{i / 100:5.2f} {order:8s} {str(step):10s} strings {np.round(a[:3], 2)} / {np.round(b[:3], 2)}  wrist {np.round(a[6:9], 2)} / "
                  f"{np.round(b[6:9], 2)}  stop {a[15] * 100:4.0f} / {b[15] * 100:4.0f} N  pads {pads:5.1f} N  hand {hz * 1000:5.1f} thing {tz * 1000:5.1f} mm")
            was = (order, step)
    print("(each pair: the function / the mover)")


def tried(job):
    import sim.run as R
    from robot.grip.grip import grip
    thing, k, away, place = job
    R.grip = M.mover
    try:
        r = R.run(thing, away, place)
        out = {"ok": bool(r["success"]), "why": r["why"], "lifted": bool(r.get("lifted")), "pushed_mm": r.get("pushed_mm")}
    except Exception as e:                               # (a network may tell the hand something the run cannot carry out)
        out = {"ok": False, "why": f"broke: {type(e).__name__}: {e}", "lifted": False, "pushed_mm": None}
    finally:
        R.grip = grip
    return thing["name"], k, out


def try_(argv):
    import argparse
    from sim.examples import tries
    from sim.world.groups import things
    c = tomllib.loads((ROOT / "sim" / "run.toml").read_text())
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--workers", type=int, default=c["check"]["workers"])
    a = ap.parse_args(argv)
    chosen = [t for t in things() if not t.get("later") and (not a.names or t["name"] in a.names)]
    jobs, res = [(t, k, away, place) for t in chosen for k, (away, place) in enumerate(tries(c))], {}
    with get_context("spawn").Pool(min(a.workers, c["check"]["workers"], len(jobs))) as pool:
        for name, k, out in pool.imap_unordered(tried, jobs, chunksize=1):
            res.setdefault(name, {})[k] = out
            if len(res[name]) == len(tries(c)):
                v = [res[name][i] for i in sorted(res[name])]
                whys = sorted({x["why"].split(";")[0].split(" (")[0] for x in v if not x["ok"]})
                print(f"{name:24s} {sum(x['ok'] for x in v):2d}/{len(v)}  lifted {sum(x['lifted'] for x in v):2d}  "
                      f"{''.join('.' if x['ok'] else 'x' for x in v)}  {'; '.join(whys)[:90]}", flush=True)
    path = M.folder() / "tries.json"
    known = json.loads(path.read_text()) if path.exists() else {}
    known.update({name: [v[i] for i in sorted(v)] for name, v in res.items()})
    path.write_text(json.dumps(known, indent=1))
    held = N.numbers()["train"]["held_tries"]
    every = sum(1 for v in res.values() if all(x["ok"] for x in v.values()))
    ok = lambda keep: (sum(x["ok"] for v in res.values() for k, x in v.items() if keep(k)), sum(1 for v in res.values() for k in v if keep(k)))
    lifted = sum(x["lifted"] for v in res.values() for x in v.values())
    print(f"→ {every} of {len(res)} things pass every try; taught tries {ok(lambda k: k not in held)}, tries kept out "
          f"{ok(lambda k: k in held)}; lifted in {lifted}")


def main(argv):
    what = argv[0] if argv else ""
    if what == "tables":
        tables()
    elif what == "same":
        same(*argv[1:2])
    elif what == "fit":
        fit(argv[1:])
    elif what == "off":
        off()
    elif what == "try":
        try_(argv[1:])
    elif what == "beside":
        beside(*argv[1:3])
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
