"""A thing with no way of gripping, drawn beside the hand (the owner, 2026-11-30: "I want to see how they look
against the hand, so that I can work out why").

    python sim/beside.py                    every thing the last check found no way for
    python sim/beside.py "book" "chopstick"

For each thing: the nearest thing the hand does have a way for is looked for, by changing one measurement at a time
([beside] in sim/run.toml: every measurement made smaller, the smallest one made bigger, the least change first). The
hand is then drawn, open, in the shape and at the place it would take that nearer thing, with the real thing lying
there instead; where the hand would stand inside the real thing it is raised until it is clear of it. Four sides,
without perspective, so the sizes can be compared (sim/film.py `picture`). The words under the picture say what was
changed and what the hand's own measurements are there.

Nothing is simulated but the fingers opening into their shape in the air; no contact, no result. Writes
data/grip/beside/<thing>.png and .json, which the website shows on the thing's page. Run it with the Python that has
the physics engine; at most `[check] workers` processes."""
import json, math, os, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import mujoco  # noqa: F401
except ModuleNotFoundError:                              # started with a Python without the physics engine: use the one that has it
    py = tomllib.loads((ROOT / "old.toml").read_text())["handsim"]["python"]
    os.execv(py, [py, *sys.argv])

import numpy as np                                       # noqa: E402

OUT = ROOT / "data" / "grip" / "beside"
VIEWS = ((115, -15), (235, -30), (25, -89), (-20, -20))  # azimuth, elevation: the side, behind the fingers, above, the front (as sim/look.py)
MEASURES = {"cylinder": ("across", "long"), "cuboid": ("long", "wide", "high"), "sphere": ("long", "wide", "high")}


def slug(name):
    return "".join(ch if ch.isalnum() else "_" for ch in name)


def nearer(thing, c):
    """The things one measurement away from `thing`, the least change first: [(how much it is changed, which
    measurement, the changed thing)]."""
    size, out = [float(x) for x in thing["size_mm"]], []
    low = min(range(len(size)), key=lambda i: size[i])
    for f in sorted(list(c["smaller"]) + list(c["bigger"]), key=lambda f: abs(math.log(f))):
        for i in range(len(size)):
            if f > 1.0 and i != low:
                continue
            new = list(size)
            new[i] = round(size[i] * f, 1)
            out.append((abs(math.log(f)), i, {**thing, "size_mm": new}))
    return out


def has_way(job):
    """Whether grip has a way for this changed thing (asked where the real thing lies), and which."""
    from robot.grip import ways
    from sim.run import GIVEN
    k, i, thing, pos, quat, real_mm = job
    pos = list(pos)
    pos[2] += (_height(thing) - real_mm) / 2000.0         # it stands on the table too
    w = ways.way({g: thing[g] for g in GIVEN if g in thing}, pos, quat)
    return k, i, thing, (w if w["way"] is not None else None), pos


def _height(t):
    d = t["size_mm"]
    if t["shape"] == "cylinder":
        return d[0] if t.get("rests") == "lying" else d[1]
    return d[2]


def draw(thing, found, c):
    """The picture and its words: the hand open as it would take `found` (a changed thing, its way, where it stands),
    the real thing lying there."""
    import mujoco
    from robot.grip.grip import grip
    from robot.hardware import motors
    from robot.senses import senses
    from sim.film import picture
    from sim.physics import old as physics
    from sim.run import GIVEN, numbers
    i, near, way, _ = found
    n = numbers()
    w = physics.World(physics.old_thing(thing))
    w.command = lambda fingers, stop_pull_N=None, pull_N=None: physics.command(w, fingers, stop_pull_N, pull_N)
    try:
        dt = w.steps_per_tick * w.dt
        pos, quat = np.array(way["pos"]), np.array(way["quat"])
        air = (pos + np.array([0.0, 0.0, c["air_m"]]), quat)
        w.hand.place(*air)
        for _ in range(round(n["run"]["settle_s"] / dt)):
            w.hand.set_target(*air)
            w.step(w.steps_per_tick)
        # the fingers open into the shape grip first asks for, in the air where nothing is touched
        out, _ = grip("take", {g: near[g] for g in GIVEN if g in near}, senses.read(w, dt), {})
        out["hand_to"] = None
        motors.send(w, out)
        w.hand.snap()
        for _ in range(round(c["open_s"] / dt)):
            w.hand.set_target(*air)
            w.step(w.steps_per_tick)
        # … and the hand is put where it would take the nearer thing, raised until it is clear of the real one
        hand = list(w.hand.geoms)                        # (the opening: between the last parts of the thumb and of the fingers)
        thumb = [g for g, p in w.hand.geoms.items() if p == 4 and "_3" in w.geom_name(g)]
        fingers = [g for g, p in w.hand.geoms.items() if p < 4 and "_3" in w.geom_name(g)]
        gap = lambda a, b: min(mujoco.mj_geomDistance(w.m, w.d, x, y, 0.5, np.zeros(6)) for x in a for y in b)
        up = 0.0
        while True:
            w.hand.place(pos + np.array([0.0, 0.0, up]), quat)
            mujoco.mj_forward(w.m, w.d)
            if gap(hand, list(w.thing_geoms) + [w.table]) >= c["clear_m"] or up > c["air_m"]:
                break
            up += c["raise_m"]
        opening = 1000.0 * gap(thumb, fingers)
        tp, hp = w.thing_pose()[0], w.hand.pose()[0]
        size = n["film"]["size"]
        far = 0.30 + 0.25 * max(thing["size_mm"]) / 1000.0
        v = [picture(w, 0.4 * hp + 0.6 * tp, az, el, far, *size) for az, el in VIEWS]
        row = np.vstack([np.hstack(v[:2]), np.hstack(v[2:])])     # two by two: wide enough to read on a phone
    finally:
        w.close()
    from PIL import Image
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(row).save(OUT / f"{slug(thing['name'])}.png")
    word = MEASURES[thing["shape"]][i]
    what = {"across": "across", "long": "long", "wide": "wide", "high": "high"}[word]
    says = (f"The open hand as it would take the nearest thing it has a way for: this one, but {near['size_mm'][i]:g} mm {what} "
            f"instead of {thing['size_mm'][i]:g}. Between the thumb's end and the fingertips it is {opening:.0f} mm open there."
            + (f" It is drawn {1000 * up:.0f} mm higher than it would go, where it is clear of the thing." if up > 0 else "")
            + " Above: from the side, from behind the fingers. Below: from straight above, from the front.")
    return says


def one(name):
    from multiprocessing import get_context
    from sim.physics import old as physics
    from sim.world.groups import things
    c = tomllib.loads((ROOT / "sim" / "run.toml").read_text())
    thing = next((t for t in things() if t["name"] == name), None)
    if thing is None:
        raise SystemExit(f"no such thing: {name}")
    w = physics.World(physics.old_thing(thing))          # where the real thing lies, settled
    try:
        w.hand.place(np.array([0.0, 0.0, 0.8]), np.array([1.0, 0.0, 0.0, 0.0]))
        w.step(round(c["run"]["settle_s"] / w.dt))
        p0, q0 = w.thing_pose()
    finally:
        w.close()
    jobs = [(k, i, t, p0.tolist(), q0.tolist(), _height(thing)) for k, i, t in nearer(thing, c["beside"])]
    with get_context("spawn").Pool(min(c["check"]["workers"], len(jobs))) as pool:
        res = [r for r in pool.imap(has_way, jobs, chunksize=1) if r[3] is not None]
    path = OUT / f"{slug(name)}.json"
    if not res:
        path.unlink(missing_ok=True)
        print(f"{name}: no thing one measurement away has a way either")
        return
    k, i, near, way, _ = min(res, key=lambda r: r[0])
    says = draw(thing, (i, near, way, None), c["beside"])
    path.write_text(json.dumps([{"picture": f"/data/grip/beside/{slug(name)}.png", "says": says}], indent=1))
    print(f"{name}: {says}\n→ {OUT / (slug(name) + '.png')}")


def main(argv):
    names = [x for x in argv if not x.startswith("--")]
    if not names:                                        # every thing the last check found no way for
        done = json.loads((ROOT / "data" / "grip" / "results.json").read_text())["things"]
        names = [n for n, t in done.items() if t.get("no_way")]
    for name in names:
        one(name)


if __name__ == "__main__":
    main(sys.argv[1:])
