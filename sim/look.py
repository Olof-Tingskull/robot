"""Stills of one run from four sides, at the moments asked for: the way to look closely at what the hand does.

    python3 sim/look.py "salt shaker" 3.4 4.6 6.0          # seconds into the run (the film's clock)
    python3 sim/look.py "wine bottle" 4.8 --seen 0 -5 0    # the thing seen 5 mm off; --place same

Writes data/grip/looks/<thing>.png: a row per moment; from the side, from behind the fingers, from straight above,
and from the front where the thumb shows. Drawn without perspective, so nothing gets smaller with distance and a
tall thing seen from above does not hide the fingers round it; the lamps dimmed where the camera looks down
(sim/film.py `picture`). Off-screen; one run, about ten seconds."""
import os, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import mujoco  # noqa: F401
except ModuleNotFoundError:                              # started with a Python without the physics engine: use the one that has it
    py = tomllib.loads((ROOT / "old.toml").read_text())["handsim"]["python"]
    os.execv(py, [py, *sys.argv])

import argparse                                          # noqa: E402

import numpy as np                                       # noqa: E402
from PIL import Image                                    # noqa: E402

from sim.film import picture                             # noqa: E402
from sim.run import run                                  # noqa: E402
from sim.world.groups import things                      # noqa: E402

VIEWS = ((115, -15), (235, -30), (25, -89), (-20, -20))  # azimuth, elevation: the side, behind the fingers, above, the front


def main():
    a = argparse.ArgumentParser()
    a.add_argument("name")
    a.add_argument("at", nargs="+", type=float)
    a.add_argument("--seen", nargs=3, type=float, default=[0.0, 0.0, 0.0], help="the thing seen this many mm off")
    a.add_argument("--place", default="moved")
    o = a.parse_args()
    thing = next((t for t in things() if t["name"] == o.name), None)
    if thing is None:
        raise SystemExit(f"no such thing: {o.name}")
    c = tomllib.loads((ROOT / "sim" / "run.toml").read_text())["film"]
    w, h = c["size"]
    far = 0.30 + 0.25 * max(thing["size_mm"]) / 1000.0
    rows, left = {}, sorted(o.at)

    def frame(world, label):
        while left and world.t >= left[0] - 1e-9:
            t = left.pop(0)
            hp, tp = world.hand.pose()[0], world.thing_pose()[0]
            rows[t] = np.hstack([picture(world, 0.4 * hp + 0.6 * tp, az, el, far, w, h) for az, el in VIEWS])

    r = run(thing, [x / 1000.0 for x in o.seen], o.place, frame=frame)
    if not rows:
        raise SystemExit("the run ended before the first moment asked for")
    out = ROOT / "data" / "grip" / "looks"
    out.mkdir(parents=True, exist_ok=True)
    path = out / ("".join(ch if ch.isalnum() else "_" for ch in o.name) + ".png")
    Image.fromarray(np.vstack([rows[t] for t in sorted(rows)])).save(path)
    print(f"{o.name}: {r['why']}\n→ {path}  (rows: {', '.join(f'{t:g} s' for t in sorted(rows))}; side, behind, above, front)")


if __name__ == "__main__":
    main()
