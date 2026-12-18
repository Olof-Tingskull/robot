"""Every designed thing tried: the thing seen exactly and 5 mm off each way, put down in two places (14 runs a thing),
and filmed: of a thing that passes every try, one run; of a thing that fails any try, every one of the 14 (the
owner, 2026-11-30: to see each try), each with its story. Writes data/grip/results.json and data/grip/new/*.mp4, which
the website shows.

    python3 sim/check.py                    # every thing
    python3 sim/check.py tomato "can"       # these only (the others keep their last result)
    python3 sim/check.py --workers 4 --no-film
    python3 sim/check.py "macaron" --every-try   # every try filmed, also of a thing that passes them all
    python3 sim/check.py --by mover              # the function deciding and the mover moving the hand (robot/grip/mover.py)
    python3 sim/check.py --by network            # the neural network in grip's place (robot/grip/network.py): its own
                                                 # results and films, in data/grip/network/; one film a thing
    python3 sim/check.py --set between           # the things in between (sim/world/between.toml) → …/between/

At most `[check] workers` processes (sim/run.toml: the owner's computer runs hot). Deterministic: the same code and
config give the same results."""
import json, os, re, statistics as st, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import mujoco  # noqa: F401
except ModuleNotFoundError:                              # started with a Python without the physics engine: use the one that has it
    py = tomllib.loads((ROOT / "old.toml").read_text())["handsim"]["python"]
    os.execv(py, [py, *sys.argv])

import argparse                                          # noqa: E402
from datetime import date                                # noqa: E402
from multiprocessing import get_context                  # noqa: E402

from robot.grip import levels                            # noqa: E402
from sim.world.groups import between, things             # noqa: E402

OUT = ROOT / "data" / "grip"


def where(by, which):
    """Where a check's results and films go: the grip function's check of the designed set in data/grip/, as always;
    another way of gripping (`by`) and another set of things (`which`) each a folder further in."""
    return OUT / ("" if by == "grip" else by) / ("" if which == "designed" else which)


def slug(name):
    return "".join(ch if ch.isalnum() else "_" for ch in name)


def one(job):
    import sim.run as R
    from robot.grip.grip import grip
    kind, thing, off, place, by, out = job
    run, OUT = R.run, Path(out)
    if by == "network":                                  # the network answers in grip's place (sim/trynet.py does the same)
        from robot.grip.network import network
        R.grip = network
    elif by == "mover":                                  # the function decides, the mover moves the hand (robot/grip/mover.py)
        from robot.grip.mover import mover
        R.grip = mover
    else:
        R.grip = grip
    if kind.startswith("film"):
        from sim.film import Film
        from sim.story import Story, draw
        name = slug(thing["name"]) + kind[4:].replace(" ", "_")          # "film" the thing's own; "film try03" one of its tries
        path = OUT / "new" / f"{name}.mp4"
        f, st = Film(path, thing, place), Story(thing)           # the film for people; the story read from the forces (sim/story.py)

        def frame(world, label):
            f.frame(world, label)
            st.frame(world, label)
        try:
            r = run(thing, off, place, frame=frame)
        finally:
            f.close()
        web = "/" + str(OUT.relative_to(ROOT))
        out = {"film": f"{web}/new/{path.name}", "filmed": r["why"], "story": None, "forces": None,
               "try": {"really_mm": r.get("really_mm"), "place": place, "ok": bool(r["success"])}}
        try:
            told = st.tell()
            out["story"] = {"events": told["events"], "numbers": told["numbers"]}
            if draw(st, path.with_name(f"{name}_forces.png")):
                out["forces"] = f"{web}/new/{name}_forces.png"
        except Exception as e:                               # the story is an aid: a fault in it must not lose the film
            out["story"] = {"events": [f"The story could not be written: {type(e).__name__}: {e}"], "numbers": {}}
        return kind, thing["name"], out
    try:
        return kind, thing["name"], run(thing, off, place)
    except Exception as e:                               # a simulation that blew up counts as a failed run
        return kind, thing["name"], {"success": False, "why": f"the simulation broke: {type(e).__name__}: {e}", "lifted": False, "way": None, "plain": None}


def sum_up(runs):
    """A thing's runs as the website wants them (robot/grip/levels.py `level`)."""
    ok = [r for r in runs if r.get("lifted")]
    pair = lambda k: [round(st.median(r.get(k, 0.0) for r in ok), 1), round(max(r.get(k, 0.0) for r in ok), 1)] if ok else [0.0, 0.0]
    why = {}
    for r in runs:
        if not r["success"]:
            first = "never lifted" if not ok else r["why"].split(";")[0].split(" (")[0]
            why[first] = why.get(first, 0) + 1
    worst = max(why, key=why.get) if why else None
    return {"passed": sum(bool(r["success"]) for r in runs), "of": len(runs), "pushed_mm": pair("pushed_mm"),
            "after_mm": pair("drag_mm"), "slid_mm": pair("slip_mm"), "why": {worst: why[worst]} if worst else {},
            "way": runs[0].get("way"), "plain": runs[0].get("plain"),
            "tries": [{"really_mm": r.get("really_mm"), "place": r.get("place"), "ok": bool(r["success"]),
                       "why": "" if r["success"] else r["why"].split(";")[0].split(" (")[0],
                       # (a try that fails but gets the thing lifted and set down near its place: robot/grip/levels.py `did`)
                       "did": bool(r["success"]) or levels.did(r["why"])} for r in runs],
            "no_way": runs[0].get("note") if runs[0].get("way") is None else None}


def main():
    c = tomllib.loads((ROOT / "sim" / "run.toml").read_text())
    a = argparse.ArgumentParser()
    a.add_argument("names", nargs="*")
    a.add_argument("--workers", type=int, default=c["check"]["workers"])
    a.add_argument("--no-film", action="store_true")
    a.add_argument("--every-try", action="store_true", help="film every try of these things, also where every try passes")
    a.add_argument("--one-film", action="store_true", help="one film a thing: its first try that fails, or the usual one")
    a.add_argument("--by", choices=("grip", "network", "mover"), default="grip", help="who answers: the grip function, the network in its place, or the function deciding and the mover moving")
    a.add_argument("--set", choices=("designed", "between"), default="designed", dest="which", help="which things")
    o = a.parse_args()
    OUT = where(o.by, o.which)
    one_film = o.one_film or o.by != "grip"              # a way of gripping that fails much would be 14 films a thing
    every = things() if o.which == "designed" else between()
    chosen = [t for t in every if not o.names or t["name"] in o.names]
    missing = set(o.names) - {t["name"] for t in every}
    if missing:
        raise SystemExit(f"no such thing: {', '.join(sorted(missing))}")
    (OUT / "new").mkdir(parents=True, exist_ok=True)
    jobs = [("run", t, list(off), place, o.by, str(OUT)) for t in chosen for place in c["places"] for off in c["seen"]["off_m"]]
    runs, films = {}, {}
    with get_context("spawn").Pool(max(1, min(o.workers, c["check"]["workers"]))) as pool:
        for (_, _, off, place, _, _), (kind, name, r) in zip(jobs, pool.imap(one, jobs, chunksize=1)):
            runs.setdefault(name, []).append({**r, "seen_off": off, "placed": place})
        if not o.no_film:
            # the films, chosen once the tries are known: of a thing that fails any try, every try (the owner,
            # 2026-11-30: "the film of every try"), and the thing's own film is the first of them that fails (the one
            # a person needs to see: the owner, 2026-11-23); else one, the thing seen exactly and carried to the
            # other place. No film where there is no way of gripping at all.
            shoot = []
            for t in chosen:
                rs = runs[t["name"]]
                if rs[0].get("way") is None:
                    continue
                if o.every_try or not all(r["success"] for r in rs):
                    first = next((i for i, r in enumerate(rs) if not r["success"]), 0)
                    shoot += [(f"film try{i:02d}", t, r["seen_off"], r["placed"], o.by, str(OUT)) for i, r in enumerate(rs)
                              if not one_film or o.every_try or i == first]
                else:
                    usual = next(r for r in rs if not any(r["seen_off"]) and r["placed"] == "moved")
                    shoot.append(("film", t, usual["seen_off"], usual["placed"], o.by, str(OUT)))
            for kind, name, r in pool.imap(one, shoot, chunksize=1):
                if kind == "film":
                    films.setdefault(name, {}).update(r)
                else:
                    films.setdefault(name, {}).setdefault("each", {})[int(kind[8:])] = r
    path = OUT / "results.json"
    done = json.loads(path.read_text()) if path.exists() else {"things": {}}
    for t in chosen:
        s = sum_up(runs[t["name"]])
        keep, each = ("film", "filmed", "story", "forces", "try"), ("film", "story", "forces")
        was = done["things"].get(t["name"], {})
        if o.no_film:                                    # the films stay as they were
            s.update({k: was.get(k) for k in keep})
            for now, old in zip(s["tries"], was.get("tries") or []):
                now.update({k: old[k] for k in each if k in old})
        else:
            mine = films.get(t["name"], {})
            for i, f in mine.get("each", {}).items():    # a film, its story and its force drawing with each try
                s["tries"][i].update({k: f[k] for k in each})
            if mine.get("each"):                         # the thing's own film: the first try that fails, or the first
                i = next((i for i, x in enumerate(s["tries"]) if not x["ok"]), 0)
                mine = {**mine["each"][i], "try": {**mine["each"][i]["try"], "n": i}}
            s.update({k: mine.get(k) for k in keep})
            used = {Path(x).name for x in [s["film"], s["forces"]] + [y.get(k) for y in s["tries"] for k in ("film", "forces")] if x}
            mine_too = re.compile(re.escape(slug(t["name"])) + r"(_works|_try\d\d)?(\.mp4|_forces\.png)")
            for f in (OUT / "new").iterdir():            # no film left from an earlier check
                if f.name not in used and mine_too.fullmatch(f.name):
                    f.unlink()
        done["things"][t["name"]] = s
        print(f"{t['name']:22s} {s['passed']:2d}/{s['of']}  {s['way'] or '-':6s} pushed {s['pushed_mm'][1]:5.1f}  after {s['after_mm'][1]:5.1f}  {next(iter(s['why']), '')}")
    done["things"] = {t["name"]: done["things"][t["name"]] for t in every if t["name"] in done["things"]}   # no thing that is gone
    done["checked"] = date.today().isoformat()
    path.write_text(json.dumps(done, indent=1))
    print(f"→ {path}")
    if not o.names and o.by == "grip" and o.which == "designed":   # a check of every thing goes in the project's log of checks
        note(done["things"])


def note(results):
    """One more entry in docs/checks.toml (the website's Timeline shows them): when, how many things pass every
    time, how many tries pass in all, and the hand's motors as they were. Written by the check itself, so that no
    result depends on somebody remembering to write it down."""
    from datetime import datetime
    from robot.hardware import motors
    h = motors.hand()
    m, thumb = h["motors"], round(127 * h["thumb"]["length_of_old"])
    with (ROOT / "docs" / "checks.toml").open("a") as f:
        f.write(f'''
[[check]]
when = "{datetime.now().astimezone().isoformat(timespec="minutes")}"
things = {len(results)}
every_time = {sum(t["passed"] == t["of"] for t in results.values())}
tries = {sum(t["passed"] for t in results.values())}
of = {sum(t["of"] for t in results.values())}
hand = "thumb {thumb} mm, fingers' first joints {m["first_joints_pull_max_N"]:g} N, thumb's root {m["thumb_root_torque_max_Nm"]:g} Nm"
''')


if __name__ == "__main__":
    main()
