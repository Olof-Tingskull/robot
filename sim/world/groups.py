"""A thing's group, from its measurements alone (sim/world/groups.toml): one of three basic shapes, its proportions
(flat or thin, long, proportional), the way it rests on the table (standing or lying, where that makes a difference),
and a size word.

A thing is as in sim/world/things.toml: `shape` (cylinder, cuboid, sphere), `size_mm` (a cylinder's width and its length
along its axis; a cuboid's x, y, z as it rests, z up; a sphere's three widths) and, for a cylinder, `rests` ("standing"
on an end or "lying" on its round side)."""
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent


def things():
    """The designed set (sim/world/things.toml), each with the defaults filled in."""
    t = tomllib.loads((HERE / "things.toml").read_text())
    return [{**t["defaults"], **o} for o in t["thing"]]


def between():
    """The things that lie between the designed ones (sim/world/between.toml): for trying a way of gripping on things
    it was never made for. With the designed set's defaults."""
    d = tomllib.loads((HERE / "things.toml").read_text())["defaults"]
    return [{**d, **o} for o in tomllib.loads((HERE / "between.toml").read_text())["thing"]]


def from_handsim(o):
    """A thing of the old grip project (radius and height, half axes, a `lying` flag) as a thing here."""
    s, d = o["shape"], [float(x) for x in o["size_mm"]]
    if s in ("cylinder", "mug", "bottle"):
        return {**o, "shape": "cylinder", "size_mm": [2 * d[0], d[1]], "rests": "lying" if o.get("lying") else "standing"}
    if s in ("sphere", "ellipsoid"):
        return {**o, "shape": "sphere", "size_mm": [2 * x for x in (d * 3 if s == "sphere" else d)]}
    return {**o, "shape": "cuboid"}


def rules():
    return tomllib.loads((HERE / "groups.toml").read_text())


def proportion(a, b, c, ratio):
    """Of three measurements, longest first: "long", "flat" or "even". Both long and flat: the stronger one."""
    long, flat = a / b, b / c
    if max(long, flat) < ratio:
        return "even"
    return "long" if long >= flat else "flat"


def measure(thing, r=None):
    """(shape, "long" | "flat" | "even", "standing" | "lying" | "", its three measurements longest first, plain words
    for them)."""
    ratio = (r or rules())["limits"]["ratio"]
    kind, d = thing["shape"].capitalize(), [float(x) for x in thing["size_mm"]]
    if kind == "Cylinder":
        wide, high = d
        three = sorted((wide, wide, high), reverse=True)
        rests = thing.get("rests", "standing")
        plain = f"{high:.0f} mm long, {wide:.0f} mm wide" if rests == "lying" else f"{wide:.0f} mm wide, {high:.0f} mm high"
        return kind, proportion(*three, ratio), rests, three, plain
    if kind == "Sphere":
        three = sorted(d, reverse=True)
        plain = f"{three[0]:.0f} mm across" if three[0] == three[2] else f"{three[0]:.0f} × {three[1]:.0f} × {three[2]:.0f} mm"
        return kind, proportion(*three, ratio), "", three, plain
    x, y, z = d                                  # a cuboid: z is up
    three = sorted(d, reverse=True)
    p = proportion(*three, ratio)
    rests = ""
    if p == "long":
        rests = "standing" if z == three[0] else "lying"
    elif p == "flat":
        rests = "lying" if z == three[2] else "standing"
    return kind, p, rests, three, f"{x:.0f} × {y:.0f} mm, {z:.0f} mm high"


def size(three, r=None):
    words = (r or rules())["size"]["words"]
    return next((w for w, top in words if top and three[1] < top), words[-1][0])


def group(thing, r=None):
    """{"shape", "form" (the shape's own word for its proportions), "rests", "size", "measured"}."""
    r = r or rules()
    kind, p, rests, three, plain = measure(thing, r)
    shape = next(s for s in r["shape"] if s["name"] == kind)
    form = next(f for f in shape["form"] if f["is"] == p)
    if rests and rests not in [w for w, _ in form.get("rests", [])]:
        rests = ""
    return {"shape": kind, "form": form["name"], "rests": rests, "size": size(three, r), "measured": plain}


def kinds(r=None):
    """Every combination there is, in the order shown: {"shape", "form", "rests", "means"}."""
    r = r or rules()
    out = []
    for s in r["shape"]:
        for f in s["form"]:
            for rests, how in f.get("rests", [["", ""]]):
                out.append({"shape": s["name"], "form": f["name"], "rests": rests,
                            "means": f["means"] + (f", {rests} {how}" if rests else "")})
    return out
