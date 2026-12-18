"""Teaching the network in turns (the owner's road: "train a neural network to answer as the function does, swap it
in, then improve it in the simulation"). One turn: the network is put in charge of every try while grip says beside
it what it would do (sim/examples.py --turn N), it is trained again on everything recorded so far (sim/train.py), and
it is tried alone in grip's place (sim/trynet.py). After each turn data/grip/network/turns.json says where it stands.

    python sim/teach.py --turns 4           four more turns, from where it stands
    python sim/teach.py --turns 1 --workers 4

Each turn's network is kept (weights_turnN.npz, with what it was measured to do). When the turns are over the best
of them is the one put back, not the last; and a turn that passes far fewer tries than the best one ends the teaching
(network.toml [teach] `stop_under`): on the night of 2026-12-02 four turns went from 320 tries of 616 to none, each
overwriting the last, and nothing stopped them.

A turn takes about half an hour on 6 processes, and longer as the examples pile up: for the night, when the owner
says so."""
import json, os, shutil, subprocess, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import mujoco  # noqa: F401
except ModuleNotFoundError:
    py = tomllib.loads((ROOT / "old.toml").read_text())["handsim"]["python"]
    os.execv(py, [py, *sys.argv])

import argparse                                          # noqa: E402

NET = ROOT / "data" / "grip" / "network"
KEPT = ("weights.npz", "report.json", "tries.json")     # a turn's network and what it was measured to do


def keep(turn):
    for f in KEPT:
        shutil.copy(NET / f, NET / f"{Path(f).stem}_turn{turn}{Path(f).suffix}")


def put_back(turn):
    for f in KEPT:
        shutil.copy(NET / f"{Path(f).stem}_turn{turn}{Path(f).suffix}", NET / f)


def stands(turn):
    """Where the network stands after this turn, from what sim/train.py and sim/trynet.py wrote."""
    report, tries = json.loads((NET / "report.json").read_text()), json.loads((NET / "tries.json").read_text())
    return {"turn": turn, "examples": report["examples"], "things": len(tries),
            "every_try": sum(1 for v in tries.values() if all(x["ok"] for x in v)),
            "lifted_some": sum(1 for v in tries.values() if any(x["lifted"] for x in v)),
            "tries": sum(len(v) for v in tries.values()), "tries_ok": sum(x["ok"] for v in tries.values() for x in v)}


def main(argv):
    c = tomllib.loads((ROOT / "sim" / "run.toml").read_text())
    ap = argparse.ArgumentParser()
    ap.add_argument("--turns", type=int, default=1)
    ap.add_argument("--workers", type=int, default=c["check"]["workers"])
    a = ap.parse_args(argv)
    path = NET / "turns.json"
    turns = json.loads(path.read_text()) if path.exists() else []
    n = min(a.workers, c["check"]["workers"])
    under = tomllib.loads((ROOT / "robot" / "grip" / "network.toml").read_text())["teach"]["stop_under"]
    for _ in range(a.turns):
        turn = (turns[-1]["turn"] if turns else 0) + 1
        for script, more in (("examples.py", ["--turn", str(turn), "--workers", str(n)]), ("train.py", []), ("trynet.py", ["--workers", str(n)])):
            subprocess.run([sys.executable, str(ROOT / "sim" / script), *more], check=True,
                           env={**os.environ, "VECLIB_MAXIMUM_THREADS": str(n), "OMP_NUM_THREADS": str(n)})
        turns.append(stands(turn))
        keep(turn)
        path.write_text(json.dumps(turns, indent=1))
        print(f"turn {turn}: {turns[-1]['every_try']} of {turns[-1]['things']} things pass every try, {turns[-1]['tries_ok']} of {turns[-1]['tries']} tries", flush=True)
        if turns[-1]["tries_ok"] < under * max(t["tries_ok"] for t in turns):
            print(f"stopped after turn {turn}: far fewer tries than the best turn", flush=True)
            break
    had = [t for t in turns if (NET / f"weights_turn{t['turn']}.npz").exists()]
    if had:
        best = max(had, key=lambda t: (t["tries_ok"], t["turn"]))
        put_back(best["turn"])
        print(f"the network kept is turn {best['turn']}'s: {best['tries_ok']} of {best['tries']} tries", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
