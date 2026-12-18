"""The neural network in grip's place: a thing's 14 tries (the check's) run with robot/grip/network.py answering
instead of robot/grip/grip.py, judged the same way. Writes data/grip/network/tries.json.

    python sim/trynet.py                        every thing that is taken with one hand
    python sim/trynet.py "salt shaker" can      these only
    python sim/trynet.py --workers 4

The set-up is the run's own (sim/run.py): the hand's start place and how long it may take are worked out from
grip's plan, as for grip itself; everything the hand then does is the network's. Nothing random."""
import json, os, sys, tomllib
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

from sim.examples import tries                           # noqa: E402
from sim.world.groups import things                      # noqa: E402

OUT = ROOT / "data" / "grip" / "network"


def one(job):
    import sim.run as R
    from robot.grip.grip import grip
    from robot.grip.network import network
    thing, k, off, place = job
    R.grip = network
    try:
        r = R.run(thing, off, place)
        out = {"ok": bool(r["success"]), "why": r["why"], "lifted": bool(r.get("lifted")), "pushed_mm": r.get("pushed_mm")}
    except Exception as e:                               # (a network may tell the hand something the run cannot carry out)
        out = {"ok": False, "why": f"broke: {type(e).__name__}: {e}", "lifted": False, "pushed_mm": None}
    finally:
        R.grip = grip
    return thing["name"], k, out


def main(argv):
    c = tomllib.loads((ROOT / "sim" / "run.toml").read_text())
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--workers", type=int, default=c["check"]["workers"])
    a = ap.parse_args(argv)
    chosen = [t for t in things() if not t.get("later") and (not a.names or t["name"] in a.names)]
    jobs = [(t, k, off, place) for t in chosen for k, (off, place) in enumerate(tries(c))]
    res = {}
    with get_context("spawn").Pool(min(a.workers, c["check"]["workers"], len(jobs))) as pool:
        for name, k, out in pool.imap_unordered(one, jobs, chunksize=1):
            res.setdefault(name, {})[k] = out
            if len(res[name]) == len(tries(c)):
                v = [res[name][i] for i in sorted(res[name])]
                whys = sorted({x["why"].split(";")[0].split(" (")[0] for x in v if not x["ok"]})
                print(f"{name:24s} {sum(x['ok'] for x in v):2d}/{len(v)}  lifted {sum(x['lifted'] for x in v):2d}  "
                      f"{''.join('.' if x['ok'] else 'x' for x in v)}  {'; '.join(whys)[:90]}", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    known = json.loads((OUT / "tries.json").read_text()) if (OUT / "tries.json").exists() else {}
    known.update({name: [v[i] for i in sorted(v)] for name, v in res.items()})
    (OUT / "tries.json").write_text(json.dumps(known, indent=1))
    every = sum(1 for v in res.values() if all(x["ok"] for x in v.values()))
    print(f"→ {every} of {len(res)} things pass every try with the network; {sum(x['ok'] for v in res.values() for x in v.values())} of {sum(len(v) for v in res.values())} tries")


if __name__ == "__main__":
    main(sys.argv[1:])
