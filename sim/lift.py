"""A thing taken and raised a little, and read: how high it came and what let go of it. For a thing with no way of
gripping yet (the owner, 2026-11-24: lift it a little first; when it is lost, see why; change one thing; again).

    python sim/lift.py "chopstick"                            seen exactly and 5 mm off each way: 7 tries, a line each
    python sim/lift.py "chopstick" --set tips.rest_mm=0.2     a number of robot/grip/grip.toml changed, for this try only
    python sim/lift.py "chopstick" --one 0 5 0                one try (seen 5 mm off, mm), every event of its story
    python sim/lift.py "chopstick" --sim hand.soft_pads.solref=[0.004,1.0]    a number of the simulation changed (the old
                                                              project's config, in memory), for this try only
    python sim/lift.py "pen" --json='{"shape": "cylinder", "size_mm": [14, 140], "weight_g": 12, "rests": "lying", "from": "above"}'

Run it with the Python that has the physics engine. A line says how far it rose of what was asked ([lift] in
sim/run.toml), whether it is in the hand at the end, and the reading: who pressed where and how hard at the moment
that decided it, which way each press pointed (under level: it pushes the thing down), how much of the skin's hold
was used, how the thing turned. Simulation data, for investigating; grip never sees it. Then `sim/trace.py` for the
ticks round that moment."""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _numbers(over):
    """robot/grip/grip.toml with `over` ({"table": {"key": value}}) put over it, in this process only."""
    from robot.grip import grip, ways
    base = ways.numbers

    def numbers():
        n = base()
        for k, v in over.items():
            n[k] = {**n.get(k, {}), **v}
        return n
    ways.numbers = grip.numbers = numbers


def read(st, r):
    """The reading of one try: (one line, the story's events)."""
    from sim.story import TOUCH_N
    if r.get("way") is None:
        return "no way of gripping it: " + r.get("note", ""), []
    told = st.tell()
    hold = [x for x in st.rows if x["label"] == "hold"]
    if not hold:
        return "the take never ended", told["events"]
    first, weight = hold[0], st.thing["weight_g"] / 1000.0 * 9.81
    words = lambda row, since=None: st._hold_words(st.moment(row, since))
    m0 = st.moment(first)
    missing = [s for s in ("thumb", "fingers") if s not in m0]
    if missing:
        return f"when the take ends the {' and the '.join(missing)} do not press it ({r.get('took')}); " + words(first), told["events"]
    off = next((x for x in hold if x["table"] < TOUCH_N and float(x["pos"][2] - first["pos"][2]) > 0.002), None)
    if off is None:
        last = hold[-1]
        return (f"it never leaves the table (it weighs {weight:.2f} N). As the lift begins: " + words(first)
                + ". At the end: " + words(last, first)), told["events"]
    # off the table: the moment it starts to fall behind the hand, or is let go of
    rise = lambda x: float(x["pos"][2] - off["pos"][2]) - float(x["hand"][0][2] - off["hand"][0][2])
    lost = next((x for x in hold if x["t"] > off["t"] and (rise(x) < -0.003 or not st._sides(x))), None)
    if lost is None:
        end = hold[-1]
        m = st.moment(end, first)
        return (f"in the hand: it has {st._turn_words(m['turned'])} and moved {m['moved_in_hand_mm']:.0f} mm in it; " + words(end)), told["events"]
    before = next((x for x in reversed(hold) if x["t"] <= lost["t"] - 0.04), off)
    m = st.moment(before, first)
    return (f"lost {1000 * float(lost['pos'][2] - first['pos'][2]):.0f} mm up, at {lost['t']:.2f} s. Just before: it has {st._turn_words(m['turned'])}"
            f" and moved {m['moved_in_hand_mm']:.0f} mm in the hand; " + words(before)), told["events"]


def _sim(over):
    """The simulation's own numbers (the old grip project's config as loaded: its files stay as they are) with `over`
    ({"hand.soft_pads.solref": value}) put over them, in this process only: an experiment, never a result."""
    from sim.physics import old as physics
    for key, value in over.items():
        name, *path = key.split(".")
        c = physics.load(name)
        for k in path[:-1]:
            c = c[k]
        c[path[-1]] = value


def one(job):
    thing, off, over, sim = job
    _numbers(over)
    _sim(sim)
    from sim.run import run
    from sim.story import Story
    st = Story(thing)
    r = run(thing, off, "same", frame=st.frame, only_lift=True)
    line, events = read(st, r)
    return {"off_mm": [round(1000 * x) for x in off], "rose_mm": r.get("rose_mm", 0.0), "asked_mm": r.get("asked_mm"),
            "in_hand": bool(r.get("in_hand")), "pushed_mm": r.get("pushed_mm"), "took": r.get("took"), "plain": r.get("plain"),
            "line": line, "events": events}


def main(argv):
    import tomllib
    from multiprocessing import get_context
    from sim.world.groups import things
    words = [x for x in argv if not x.startswith("--")]
    more = json.loads(next((x[7:] for x in argv if x.startswith("--json=")), "{}"))
    over, sim = {}, {}
    for i, x in enumerate(argv):
        if x == "--set":
            key, value = argv[i + 1].split("=", 1)
            table, name = key.split(".", 1)
            over.setdefault(table, {})[name] = json.loads(value)
        if x == "--sim":
            key, value = argv[i + 1].split("=", 1)
            sim[key] = json.loads(value)
    words = [x for x in words if "=" not in x]
    thing = dict(next((t for t in things() if t["name"] == words[0]), {"name": words[0]}), **more)
    c = tomllib.loads((Path(__file__).resolve().parent / "run.toml").read_text())
    if "--one" in argv:
        offs = [tuple(float(v) / 1000 for v in (words[1:4] if len(words) >= 4 else (0, 0, 0)))]
    else:
        offs = [tuple(o) for o in c["seen"]["off_m"]]
    jobs = [(thing, off, over, sim) for off in offs]
    if len(jobs) == 1:
        res = [one(jobs[0])]
    else:
        with get_context("spawn").Pool(min(6, c["check"]["workers"], len(jobs))) as pool:
            res = pool.map(one, jobs, chunksize=1)
    print(f"{thing['name']}: {res[0]['plain'] or 'no way of gripping'}" + (f"   {over}" if over else "") + (f"   AN EXPERIMENT, the simulation changed: {sim}" if sim else ""))
    if res[0]["plain"] is None:
        print("  " + res[0]["line"])
        return
    for r in res:
        print(f"  seen {str(r['off_mm']):11s} rose {r['rose_mm']:5.1f} of {r['asked_mm'] or 0:.0f} mm, {'IN THE HAND' if r['in_hand'] else 'not held  '}  pushed {r['pushed_mm'] or 0:.0f} mm | {r['line']}")
        if "--one" in argv or "--events" in argv:
            for e in r["events"]:
                print("        ", e)
    print(f"  {sum(r['in_hand'] for r in res)} of {len(res)} in the hand")


if __name__ == "__main__":
    main(sys.argv[1:])
