"""Growing the network instead of guessing its size (the owner's idea, 2026-12-03; numbers in sim/grow.toml): begin
with two small layers, train until it gets no better, make it wider or deeper without changing any answer, train
again, and go on. Taught on the function's own tries (not the turns): can a network do exactly as the function does
on them, and how big must it be?

    python sim/grow.py                  the whole road (an hour or two: for the night, when the owner says so)
    python sim/grow.py --small          a minute's rehearsal with tiny sizes on one thing
    python sim/grow.py --workers 4

For each size it says how far the network is from the function, tick by tick, on the tries it was taught and on
the tries kept out (network.toml [train] `held_tries`), and for some sizes ([grow] `tried`) how many tries it passes
in the function's place, the taught ones and the kept-out ones apart. Everything is written to
data/grip/network/grow/ (grow.json; the fitting itself is sim/growfit.py's, with PyTorch). The network the website
shows and the turns teach (data/grip/network/weights.npz) is not touched."""
import json, os, subprocess, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import mujoco  # noqa: F401
except ModuleNotFoundError:
    py = tomllib.loads((ROOT / "old.toml").read_text())["handsim"]["python"]
    os.execv(py, [py, *sys.argv])

import argparse                                          # noqa: E402
from multiprocessing import get_context                  # noqa: E402

import numpy as np                                       # noqa: E402

from robot.grip import network as N                      # noqa: E402
from sim.examples import tries                           # noqa: E402
from sim.train import EXAMPLES, off, rows_of             # noqa: E402
from sim.world.groups import things                      # noqa: E402

_W = {}


def one(job):
    """One try with the network of this weights file in the function's place."""
    import sim.run as R
    from robot.grip.grip import grip
    thing, k, off_m, place, path = job
    if path not in _W:
        with np.load(path) as z:
            _W[path] = {n: z[n] for n in z.files}
    kept = N.weights
    N.weights = lambda: _W[path]
    R.grip = N.network
    try:
        r = R.run(thing, off_m, place)
        ok, lifted = bool(r["success"]), bool(r.get("lifted"))
    except Exception:                                    # (a network may tell the hand something the run cannot carry out)
        ok, lifted = False, False
    finally:
        R.grip, N.weights = grip, kept
    return thing["name"], k, ok, lifted


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--small", action="store_true")
    ap.add_argument("--workers", type=int)
    a = ap.parse_args(argv)
    run, c = tomllib.loads((ROOT / "sim" / "run.toml").read_text()), tomllib.loads((ROOT / "sim" / "grow.toml").read_text())
    key = "small" if a.small else "grow"
    g = {**c["grow"], **(c["small"] if a.small else {})}
    held = N.numbers()["train"]["held_tries"]
    out = ROOT / "data" / "grip" / "network" / ("grow_small" if a.small else "grow")
    out.mkdir(parents=True, exist_ok=True)
    chosen = [t for t in things() if not t.get("later")][:g.get("things")]
    names = {t["name"] for t in chosen}
    sets = {"taught": [], "kept": []}
    for path in sorted(EXAMPLES.glob("*.npz")):          # the function's own tries only
        with np.load(path) as z:
            name = str(z["name"])
        if name in names:
            sets["kept" if int(path.stem.rsplit("__", 1)[1]) in held else "taught"].append(rows_of(path))
    cat = lambda v: (np.concatenate([x for x, _ in v]), np.concatenate([y for _, y in v]))
    taught, kept = cat(sets["taught"]), cat(sets["kept"])
    print(f"{len(taught[0])} taught moments of {len(names)} things ({len(sets['taught'])} tries); kept out: {len(kept[0])} moments ({len(sets['kept'])} tries)", flush=True)
    for n, v in (("x", taught[0]), ("y", taught[1]), ("xh", kept[0]), ("yh", kept[1])):
        np.save(out / f"{n}.npy", v)
    subprocess.run([str(ROOT / N.numbers()["train"]["python"]), str(ROOT / "sim" / "growfit.py"), str(out), key], check=True)
    for n in ("x", "y", "xh", "yh"):
        (out / f"{n}.npy").unlink()

    report = json.loads((out / "curve.json").read_text())
    for s in report:
        with np.load(out / f"stage_{s['stage']}.npz") as z:
            w = {n: z[n] for n in z.files}
        s["taught"], s["kept_out"] = off(w, taught), off(w, kept)
        s["times_through"], s["miss"] = len(s["times"]), {k: s["times"][-1][k] for k in ("taught", "kept_out")}
        wrist = lambda r: r["parts"][2]["typical"]
        print(f"size {s['stage']} {s['layers']} ({s['weights']} weights, {s['times_through']} times through{'' if s['flat'] else ', not yet flat'}): "
              f"the wrist's step off by {wrist(s['taught']):.4f} mm a tick on the taught tries, {wrist(s['kept_out']):.4f} on the kept-out", flush=True)
    (out / "grow.json").write_text(json.dumps(report, indent=1))

    os.environ["VECLIB_MAXIMUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"     # one core a process: never more than the workers
    every = list(enumerate(tries(run)))
    which = [(k, t) for k, t in every if not a.small or k in g["tries"]]
    workers = min(a.workers or run["check"]["workers"], run["check"]["workers"])
    for s in report:
        if s["stage"] not in g["tried"]:
            continue
        jobs = [(t, k, o, place, str(out / f"stage_{s['stage']}.npz")) for t in chosen for k, (o, place) in which]
        res = {}
        with get_context("spawn").Pool(min(workers, len(jobs))) as pool:
            for name, k, ok, lifted in pool.imap_unordered(one, jobs, chunksize=1):
                res.setdefault(name, {})[k] = ok
        count = lambda keep: [sum(ok for v in res.values() for k, ok in v.items() if keep(k)), sum(1 for v in res.values() for k in v if keep(k))]
        s["in_charge"] = {"things": len(res), "every_try": sum(all(v.values()) for v in res.values()),
                          "taught_tries": count(lambda k: k not in held), "kept_out_tries": count(lambda k: k in held),
                          "by_thing": {name: sum(v.values()) for name, v in sorted(res.items())}}
        i = s["in_charge"]
        print(f"size {s['stage']} in the function's place: {i['every_try']} of {i['things']} things pass every try; the taught tries "
              f"{i['taught_tries'][0]} of {i['taught_tries'][1]}, the kept-out tries {i['kept_out_tries'][0]} of {i['kept_out_tries'][1]}", flush=True)
        (out / "grow.json").write_text(json.dumps(report, indent=1))
    print(f"→ {out / 'grow.json'}")


if __name__ == "__main__":
    main(sys.argv[1:])
