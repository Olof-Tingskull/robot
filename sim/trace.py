"""One run looked into tick by tick: what the hand is told beside what every joint on both sides really does, where
each side stands against the thing, what it feels, and how the thing has moved. Or, at given seconds, every contact in
the simulation with its push. (Films and the story say what happened; this says where a press went. It found, on the
night of 2026-11-23, that curled fingertips open under a press, that they scraped the table on their way in, and
which finger flicked a marker away.)

    python sim/trace.py "table knife" 2.2 6.0                 every 15th tick between those seconds
    python sim/trace.py "table knife" 4.8 5.2 --every=2       closer
    python sim/trace.py "table knife" 2.2 6.0 0 -5 0          the thing seen 5 mm off (mm, as the check's tries)
    python sim/trace.py "marker" --touches 4.9 5.3            every contact at those seconds
    python sim/trace.py "macaron" --touches 2.9 --off=5,0,0   … with the thing seen 5 mm off
    python sim/trace.py "pen" 0 9 --json='{"shape": "cylinder", "size_mm": [14, 140], "weight_g": 12, "rests": "lying", "from": "above"}'

Run it with the Python that has the physics engine. A line reads: time, grip's step, the closing's state; told: the
thumb's bend and lift (degrees), the fingers' first joints' closing, the two strings' extra pull (N); the thumb's lift
and its two outer joints, the index finger's three joints (degrees); for the thumb and the index finger, the part
nearest the thing, how far off it is (mm, under nought: sunk into the skin) and where on the thing (mm, in the thing's
own directions from its middle); what the thumb's inside and its tip's end feel and what the four fingers feel
together (N); how far the thing has moved (mm)."""
import json, math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mujoco                                    # noqa: E402
import numpy as np                               # noqa: E402

import sim.run as R                              # noqa: E402
from robot.bodymap import old                    # noqa: E402
from sim.world.groups import things              # noqa: E402


def main(argv):
    words = [x for x in argv if not x.startswith("--")]
    more = json.loads(next((x[7:] for x in argv if x.startswith("--json=")), "{}"))
    every = int(next((x[8:] for x in argv if x.startswith("--every=")), "15"))
    thing = dict(next((t for t in things() if t["name"] == words[0]), {"name": words[0]}), **more)
    last, tick, start = {}, [0], {}
    asked = R.grip

    def grip(order, given, sense, note):         # what grip answered this tick
        out, note = asked(order, given, sense, note)
        last.update(state=note.get("fn", {}).get("state", {}), step=note.get("step"), out=out)
        return out, note
    R.grip = grip

    if "--touches" in argv:
        when = [float(x) for x in words[1:]]

        def frame(w, label):
            if not when or w.t < when[0]:
                return
            when.pop(0)
            f, feel = np.zeros(6), w.hand.feel()
            print("%.2f s: the five digits' insides feel %s N, their ends %s N" % (w.t, np.round(feel.parts()[:5], 2), np.round(feel.tips, 2)))
            for i in range(w.d.ncon):
                c = w.d.contact[i]
                mujoco.mj_contactForce(w.m, w.d, i, f)
                print("    %-14s %-14s pushes %.2f N, %.1f mm deep, %.1f mm above the table" % (
                    w.geom_name(c.geom1), w.geom_name(c.geom2), f[0], -1000 * c.dist, 1000 * c.pos[2]))
        off = tuple(float(v) / 1000 for v in next((x[6:] for x in argv if x.startswith("--off=")), "0,0,0").split(","))
    else:
        t0, t1 = float(words[1]), float(words[2])
        off = tuple(float(v) / 1000 for v in words[3:6]) if len(words) >= 6 else (0.0, 0.0, 0.0)
        J = old.JOINTS

        def frame(w, label):
            tick[0] += 1
            at = w.thing_pose()[0]
            start.setdefault("at", at.copy())
            if tick[0] % every or not (t0 <= w.t <= t1):
                return
            g_thing = sorted(w.thing_geoms)[0]
            turn = w.d.geom_xmat[g_thing].reshape(3, 3)
            sides = []
            for part, name in ((4, "thumb"), (0, "index")):
                best, fromto = None, np.zeros(6)
                for g, p in w.hand.geoms.items():
                    if p == part:
                        far = mujoco.mj_geomDistance(w.m, w.d, g, g_thing, 0.2, fromto)
                        if best is None or far < best[0]:
                            best = (far, w.geom_name(g), fromto.copy())
                sides.append("%s %-11s %5.1f off at %s" % (name, best[1], 1000 * best[0], np.round(1000 * (turn.T @ (best[2][:3] - at)), 1)))
            s, feel = last.get("state", {}), w.hand.feel()
            deg = lambda n: math.degrees(float(feel.joints[J.index(n)]))
            pull = last.get("out", {}).get("pull_N") or [0, 0]
            print("%.2f %-6s %-8s told bend %.3f lift %4.1f fingers %.3f pull %3.0f %3.0f | thumb %5.1f %5.1f %5.1f | index %5.1f %5.1f %5.1f | %s | feels thumb %.2f tip %.2f fingers %.2f | moved %s" % (
                w.t, (last.get("step") or "")[:6], s.get("state", "")[:8], s.get("bend", 0), math.degrees(s.get("lift", 0)), s.get("fingers_now", 0),
                pull[0], pull[1], deg("thumb_lift"), deg("thumb_2"), deg("thumb_3"), deg("index_1"), deg("index_2"), deg("index_3"),
                " | ".join(sides), feel.parts()[4], feel.tips[4], float(np.maximum(feel.parts()[:4], feel.tips[:4]).sum()),
                np.round(1000 * (at - start["at"]), 1)))
    r = R.run(thing, off, "same", frame=frame)
    print(r.get("plain"), "->", r["why"])


if __name__ == "__main__":
    main(sys.argv[1:])
