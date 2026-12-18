"""The physics, for now: the old grip project's simulated hand, table and thing (MuJoCo 3.3.2), used as they are until
they are moved here. A thing of sim/world/things.toml is turned into the old project's kind of thing."""
import os, sys, tomllib
from pathlib import Path

OLD = tomllib.loads((Path(__file__).resolve().parents[2] / "old.toml").read_text())["handsim"]
os.environ["HANDSIM_VARIANT"] = OLD["variant"]
if OLD["folder"] not in sys.path:
    sys.path.insert(0, OLD["folder"])

from handsim.config import load                             # noqa: E402
from handsim.objects import long_axis, rest_z, upright      # noqa: E402,F401
from handsim.score import judge                             # noqa: E402,F401
from handsim.world import World                             # noqa: E402,F401

from robot.hardware import motors as _motors                # noqa: E402
from handsim import scene as _scene                         # noqa: E402
_motors.over_old(load, _scene)                              # the hand as robot/hardware says it (motors, thumb), before a hand is built
OWN = tomllib.loads((Path(__file__).parent / "physics.toml").read_text())
load("hand")["soft_pads"].update(OWN["skin"])                # the skin as it is here


def _firm_stops(scene, n):
    """The joints' end stops made firm (physics.toml [stops]): every joint of the old project's hand model that has
    an end stop gets a stiffer one, and a little inertia where it has none. The old project's files stay as they are."""
    if getattr(scene, "stops_as_here", False):
        return
    as_was = scene.hand_xml

    def hand_xml():
        import re

        def fix(m):
            line, name = m.group(0), m.group(1)
            if "solreflimit" not in line:
                return line
            line = re.sub(r'solreflimit="[^"]*"', f'solreflimit="{n["solref"][0]:g} {n["solref"][1]:g}"', line)
            more = n["first_inertia_kg_m2"] if name.endswith("_1") else n["outer_inertia_kg_m2"]
            return line if "armature" in line or not more else line.replace(" />", f' armature="{more:g}" />')

        s = as_was()
        out = re.sub(r'<joint name="([a-z_0-9]+)"[^>]*/>', fix, s)
        assert out != s, "the old hand's model has no joint with an end stop"
        return out

    scene.hand_xml, scene.stops_as_here = hand_xml, True


_firm_stops(_scene, OWN["stops"])


def command(world, fingers, stop_pull_N=None, pull_N=None):
    """The fingers' motors told what to do. `stop_pull_N`: with the fingers told fully closed, their string pulls
    this hard when they stand at their stop, instead of the old project's fixed "fully closed" (10 mm past the stops:
    40 N). `pull_N`: [the first joints' string, the outer joints'] pull this much harder than their place asks,
    wherever they stand. The pretend motor holds a place, so a pull is a place that much further on."""
    h = world.hand
    if not hasattr(h, "as_built"):
        h.as_built = (h.len_open.copy(), h.len_closed.copy())
    gain = [float(h.m.actuator_gainprm[a][0]) for a in h.act_t]                # N per metre a string is off its place
    opened, closed = h.as_built[0].copy(), h.as_built[1].copy()
    if stop_pull_N is not None and fingers.close[0] >= 1.0 - 1e-9:
        closed[0] -= max(0.0, float(stop_pull_N) - gain[0] * load("hand")["servos"]["tendon_overdrive_m"]) / gain[0]
    for i, f in enumerate(pull_N or ()):
        opened[i] -= float(f) / gain[i]
        closed[i] -= float(f) / gain[i]
    h.len_open, h.len_closed = opened, closed
    h.command(fingers)


def old_thing(t):
    """A thing here (shape, size_mm, rests, weight_g, friction) as the old project's simulation builds it."""
    d = [x / 1000.0 for x in t["size_mm"]]
    o = {"name": t.get("name", "thing"), "mass_kg": t["weight_g"] / 1000.0, "friction": t.get("friction", 0.6),
         "color": t.get("color", [0.55, 0.62, 0.70])}
    if t["shape"] == "cylinder":
        lying = t.get("rests") == "lying"
        if lying and t.get("rolling"):                   # a little rolling resistance on the table (sim/world/things.toml [defaults])
            o["rolling"] = float(t["rolling"])
        return {**o, "shape": "cylinder", "size_m": [d[0] / 2, d[1]], "lying": lying}
    if t["shape"] == "cuboid":
        return {**o, "shape": "box", "size_m": d}
    if d[0] == d[1] == d[2]:
        return {**o, "shape": "sphere", "size_m": [d[0] / 2]}
    return {**o, "shape": "ellipsoid", "size_m": [x / 2 for x in d]}
