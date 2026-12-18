"""Teaching the mover by doing (the owner, 2026-12-17): the mover moves the hand, the function runs beside it with its
own notebook, as always, and what the function would have told the hand at every tick is written down. The mover is
then taught those answers beside the ones it had from watching, and leads again.

    python sim/practice.py shake [--workers N]     the function itself, its answers carried out a little wrong
    python sim/practice.py lead <name>             the mover leads the short look's tries; scored, the function's answers kept
    python sim/practice.py teach <name> <from...>  fitted again on the tables and the answers kept in those leads; the weights
                                                   of before are kept as weights_before_<name>.npz
    python sim/practice.py look                    the whole short look: shake, lead, teach, lead, ... ([practice] turns)
    python sim/practice.py back <name>             the weights of before <name> put back

Numbers in robot/grip/mover.toml [practice], [shake]. Everything goes to data/grip/network/mover/practice/. The tries
kept out of the teaching (network.toml held_tries) are led and scored, and their answers are never taught."""
import json, os, shutil, subprocess, sys, tomllib, zlib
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


def folder():
    return M.folder() / "practice"


def slug(name):
    return "".join(ch if ch.isalnum() else "_" for ch in name)


def led(job):
    """One try. `how`: ("lead", name) the mover in charge, the function's answer at every tick kept; ("shake", mm) the
    function in charge, its answer carried out a little wrong."""
    import sim.run as R
    from robot.grip.grip import grip
    thing, k, away, place, how = job
    xs, ys = [], []

    def lead(order, given, sense, note):                 # robot/grip/mover.py `mover`, with what it was asked and the function's answer kept
        mine = T.seen(note.get("mover", {}), order, sense)
        fn_out, fn_note = grip(order, given, sense, {key: v for key, v in note.items() if key != "mover"})
        x = M.asked(order, given, sense, mine["seen0"], M.row_of(fn_note, mine["seen0"][0]), mine.get("last", np.zeros(M.ANSWER)))
        out = N.said(N.forward(M.weights(), x).astype(float), sense)
        out["done"], out["says"] = fn_out["done"], "the mover: " + str(fn_note.get("step", ""))
        mine["last"] = N.answer(out, sense).tolist()
        xs.append(x.astype(np.float32))
        ys.append(N.answer(fn_out, sense).astype(np.float32))
        return out, {**fn_note, "mover": mine}

    c = M.numbers()["shake"]
    rng = np.random.default_rng(c["seed"] + zlib.crc32(f"{thing['name']} {k}".encode()))

    def shake(order, given, sense, note):                # the function decides and believes it was obeyed; the hand is told a little wrong
        was = note.get("shake", {"wrist": [0.0, 0.0, 0.0], "strings": [0.0, 0.0, 0.0]})
        out, fn_note = grip(order, given, sense, {key: v for key, v in note.items() if key != "shake"})
        mm = float(how[1])
        wander = lambda e, top: np.clip(c["keep"] * np.asarray(e) + (1 - c["keep"]) * 3.0 * top * rng.normal(0.0, 1.0, 3), -top, top)
        e = {"wrist": wander(was["wrist"], mm / 1000.0).tolist(), "strings": wander(was["strings"], c["strings"]).tolist()}
        if out.get("hand_to") is not None:
            out["hand_to"] = [(np.asarray(out["hand_to"][0], float) + np.asarray(e["wrist"])).tolist(), out["hand_to"][1]]
        f = out["fingers"]
        f.close = tuple(float(np.clip(v + d, 0.0, 1.0)) for v, d in zip(f.close, e["strings"]))
        return out, {**fn_note, "shake": e}

    R.grip = lead if how[0] == "lead" else shake
    try:
        r = R.run(thing, away, place)
        res = {"ok": bool(r["success"]), "why": r["why"], "lifted": bool(r.get("lifted"))}
    except Exception as e:
        res = {"ok": False, "why": f"broke: {type(e).__name__}: {e}", "lifted": False}
    finally:
        R.grip = grip
    if how[0] == "lead" and xs:
        (folder() / how[1]).mkdir(parents=True, exist_ok=True)
        np.savez(folder() / how[1] / f"{slug(thing['name'])}__{k:02d}.npz", x=np.stack(xs), y=np.stack(ys))
    return thing["name"], k, res


def round_(how, ks, workers, label):
    from sim.examples import tries
    from sim.world.groups import things
    c = tomllib.loads((ROOT / "sim" / "run.toml").read_text())
    all_ = tries(c)
    jobs = [(t, k, *all_[k], how) for t in things() if not t.get("later") for k in ks]
    res = {}
    with get_context("spawn").Pool(min(workers, c["check"]["workers"])) as pool:
        for name, k, out in pool.imap_unordered(led, jobs, chunksize=1):
            res.setdefault(name, {})[str(k)] = out
    held = set(N.numbers()["train"]["held_tries"])
    count = lambda keep, key: sum(x[key] for v in res.values() for k, x in v.items() if keep(int(k)))
    n = lambda keep: sum(1 for v in res.values() for k in v if keep(int(k)))
    s = {"label": label, "tries": n(lambda k: True), "pass": count(lambda k: True, "ok"), "lifted": count(lambda k: True, "lifted"),
         "taught": [count(lambda k: k not in held, "ok"), n(lambda k: k not in held)],
         "kept_out": [count(lambda k: k in held, "ok"), n(lambda k: k in held)],
         "things_every_try": sum(all(x["ok"] for x in v.values()) for v in res.values()), "things": len(res)}
    folder().mkdir(parents=True, exist_ok=True)
    (folder() / f"{label}.json").write_text(json.dumps({"sum": s, "tries": res}, indent=1))
    print(f"{label}: {s['pass']} of {s['tries']} tries pass (taught {s['taught'][0]}/{s['taught'][1]}, kept out {s['kept_out'][0]}/"
          f"{s['kept_out'][1]}); lifted in {s['lifted']}; {s['things_every_try']} of {s['things']} things every try", flush=True)
    return s


def gather(names):
    """The function's answers beside the mover in these leads, the tries kept out left out, as one file for the fitting."""
    held, xs, ys = set(N.numbers()["train"]["held_tries"]), [], []
    for name in names:
        for f in sorted((folder() / name).glob("*.npz")):
            if int(f.stem.rsplit("__", 1)[1]) in held:
                continue
            with np.load(f) as z:
                xs.append(z["x"]), ys.append(z["y"])
    path = folder() / f"answers_{'_'.join(names)}.npz"
    np.savez(path, x=np.concatenate(xs), y=np.concatenate(ys))
    print(f"{len(xs)} tries, {sum(len(x) for x in xs)} moments of the function's answers beside the mover → {path.name}", flush=True)
    return path


def teach(name, names):
    w = M.folder() / "weights.npz"
    shutil.copyfile(w, M.folder() / f"weights_before_{name}.npz")
    py = ROOT / N.numbers()["train"]["python"]
    subprocess.run([str(py), str(ROOT / "sim" / "moverfit.py"), str(M.numbers()["train"]["epochs"]), str(gather(names))], check=True)
    shutil.copyfile(w, folder() / f"weights_{name}.npz")


def back(name):
    shutil.copyfile(M.folder() / f"weights_before_{name}.npz", M.folder() / "weights.npz")
    print(f"the weights of before {name} are back")


def look(workers):
    p, sh = M.numbers()["practice"], M.numbers()["shake"]
    out = []
    for mm in sh["wrist_mm"]:
        out.append(round_(("shake", mm), sh["tries"], workers, f"shaken_{mm:g}mm"))
    out.append(round_(("lead", "lead0"), p["tries"], workers, "lead0"))
    for t in range(1, p["turns"] + 1):
        teach(f"turn{t}", [f"lead{i}" for i in range(t)])
        out.append(round_(("lead", f"lead{t}"), p["tries"], workers, f"lead{t}"))
    (folder() / "look.json").write_text(json.dumps(out, indent=1))
    print("done", flush=True)


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("what")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args(argv)
    if a.what == "shake":
        for mm in M.numbers()["shake"]["wrist_mm"]:
            round_(("shake", mm), M.numbers()["shake"]["tries"], a.workers, f"shaken_{mm:g}mm")
    elif a.what == "lead":
        round_(("lead", a.names[0]), M.numbers()["practice"]["tries"], a.workers, a.names[0])
    elif a.what == "teach":
        teach(a.names[0], a.names[1:])
    elif a.what == "back":
        back(a.names[0])
    elif a.what == "look":
        look(a.workers)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
