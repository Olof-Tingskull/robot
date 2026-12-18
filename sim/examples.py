"""The examples the neural network learns from: every tick of real runs, what grip was asked and what it answered
(the owner: "the examples come from real runs and variations of them; inputs that could never happen would only
confuse it"). Each of a thing's 14 tries (sim/check.py's: seen exactly and 5 mm off each way, two places) is run
with grip as it is and written to data/grip/examples/<thing>__<try>.npz: `ticks` (a row a tick: robot/grip/network.py
`recorded`), `given` (the thing as grip is told it), `ok` (whether the try passed).

    python sim/examples.py                      every thing that is taken with one hand
    python sim/examples.py "salt shaker" can    these only
    python sim/examples.py --workers 4
    python sim/examples.py --turn 1             the network in charge (it must have been trained: sim/train.py)

`--turn N` (1, 2, …): the tries are run with the network answering, and grip is asked beside it, on the same
senses and with its own note, what it would do at each moment the network comes to. Those are the examples written
(data/grip/examples/turnN/): the moments are the network's, the answers grip's. On a share of the ticks
(network.toml [teach] `grip_share`, less each turn) grip's answer is the one carried out, so that the hand does not
stray so far that grip's own plan no longer says anything sensible about where it is.

Nothing random but that share's seeded draw: the same code, config and weights give the same examples. About as long
as a check without films."""
import json, os, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import mujoco  # noqa: F401
except ModuleNotFoundError:                              # started with a Python without the physics engine: use the one that has it
    py = tomllib.loads((ROOT / "old.toml").read_text())["handsim"]["python"]
    os.execv(py, [py, *sys.argv])

import argparse                                          # noqa: E402
from multiprocessing import get_context                  # noqa: E402

import numpy as np                                       # noqa: E402

from sim.world.groups import things                      # noqa: E402

OUT = ROOT / "data" / "grip" / "examples"


def slug(name):
    return "".join(ch if ch.isalnum() else "_" for ch in name)


def one(job):
    import sim.run as R
    from robot.grip.grip import grip
    from robot.grip import network as N
    thing, k, off, place, turn, share, seed = job
    rows, shadow = [], {"note": {}, "lost": False}
    rng = np.random.default_rng([seed, turn, k, sum(thing["name"].encode())])

    def asked(order, given, sense, note):                # grip in charge: what it was asked and what it answered
        out, note = grip(order, given, sense, note)
        rows.append(N.recorded(order, sense, out))
        return out, note

    def tried(order, given, sense, note):                # the network in charge, grip saying beside it what it would do
        last = list(note.get("last", [0.0] * N.LAST))
        mine, note = N.network(order, given, sense, note)
        if shadow["lost"]:
            return mine, note
        try:
            out, shadow["note"] = grip(order, given, sense, shadow["note"])
        except Exception:                                # grip cannot follow from here (a moment it has no step for): no more examples of this try
            shadow["lost"] = True
            return mine, note
        rows.append(np.concatenate([N.recorded(order, sense, out), last]))
        if rng.random() < share:                         # this tick grip's answer is the one carried out
            note["last"] = N.remembered(N.answer(out, sense))
            return {**out, "says": "grip, beside the network"}, note
        return mine, note

    R.grip = tried if turn else asked
    try:
        r = R.run(thing, off, place)
        ok = bool(r["success"])
    except Exception:                                    # (a network may tell the hand something the run cannot carry out)
        ok = False
    finally:
        R.grip = grip
    given = {key: thing[key] for key in R.GIVEN if key in thing}
    out = OUT if not turn else OUT / f"turn{turn}"
    out.mkdir(parents=True, exist_ok=True)
    if rows:
        np.savez_compressed(out / f"{slug(thing['name'])}__{k:02d}.npz", ticks=np.array(rows), given=json.dumps(given),
                            name=thing["name"], ok=ok)
    return thing["name"], k, len(rows), ok


def tries(c):
    """A thing's 14 tries, in the check's order: (how far off it is seen, the place it is put)."""
    return [(list(off), place) for place in c["places"] for off in c["seen"]["off_m"]]


def main(argv):
    c = tomllib.loads((ROOT / "sim" / "run.toml").read_text())
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--workers", type=int, default=c["check"]["workers"])
    ap.add_argument("--turn", type=int, default=0)
    a = ap.parse_args(argv)
    from robot.grip.network import numbers
    t = numbers()["teach"]
    share = t["grip_share"][min(a.turn, len(t["grip_share"])) - 1] if a.turn else 1.0
    chosen = [t for t in things() if not t.get("later") and (not a.names or t["name"] in a.names)]
    jobs = [(t, k, off, place, a.turn, share, numbers()["net"]["seed"]) for t in chosen for k, (off, place) in enumerate(tries(c))]
    n = min(a.workers, c["check"]["workers"], len(jobs))
    done = {}
    with get_context("spawn").Pool(n) as pool:
        for name, k, ticks, ok in pool.imap_unordered(one, jobs, chunksize=1):
            done.setdefault(name, []).append((ticks, ok))
            if len(done[name]) == len(tries(c)):
                print(f"{name:24s} {sum(t for t, _ in done[name]):7d} ticks  {sum(o for _, o in done[name])}/{len(done[name])} tries passed", flush=True)
    print(f"→ {OUT}  ({sum(t for v in done.values() for t, _ in v)} ticks of {len(done)} things)")


if __name__ == "__main__":
    main(sys.argv[1:])
