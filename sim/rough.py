"""The grip function tried in a rough world (the owner, 2026-12-17): the wrist put a little wrong, motors that stand
off their place, stick, are weak, slow or late, touch and joint readings that are noisy, a thing that is slippery or
heavier than said. The function is as it is and believes it is obeyed; the world round it is wrong. Everything wrong
is in sim/rough.toml, one named trouble a pass.

    python sim/rough.py wrist_2mm touch            these troubles, every thing taken with one hand
    python sim/rough.py every                      every trouble of rough.toml, one after another
    python sim/rough.py all --only cork "tea light" --tries 0 5 12
    python sim/rough.py late touch --set fragile   a named few of rough.toml [sets]
    python sim/rough.py --table                    what is on file, as one table

Results in data/grip/rough/<trouble>.json. Deterministic: an error is drawn from the seed, the thing's name and the
try, each kind of error from its own draw (one more kind of trouble does not change the others')."""
import dataclasses, json, math, os, sys, tomllib, zlib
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

OUT = ROOT / "data" / "grip" / "rough"
KINDS = ("wrist", "turn", "motors", "angles", "fixed", "touch", "joints", "seen")


def numbers():
    return tomllib.loads((ROOT / "sim" / "rough.toml").read_text())


def _turned(quat, rotvec):
    """`quat` turned by a small rotation (a vector: its direction the axis, its length the angle, rad)."""
    from robot.bodymap.old import quat_mul
    a = float(np.linalg.norm(rotvec))
    if a < 1e-12:
        return np.asarray(quat, float)
    return quat_mul(np.concatenate([[math.cos(a / 2)], math.sin(a / 2) * np.asarray(rotvec) / a]), np.asarray(quat, float))


class Rough:
    """One try's wrong world. sim/run.py asks it: `thing` (the thing as it really is), `world` (the motors as they
    really are), `sense` (what the hand is told it senses), `out` (what reaches the motors of what grip said), `wrist`
    (where the wrist really goes)."""

    def __init__(self, trouble, name, k, dt=0.01):
        c = numbers()
        self.c, self.keep = {**trouble}, math.exp(-dt / c["rough"]["wander_s"])
        base = c["rough"]["seed"] + zlib.crc32(f"{name} {k}".encode())
        self.rng = {kind: np.random.default_rng([base, i]) for i, kind in enumerate(KINDS)}
        self.follow = 1.0 - math.exp(-dt / c["rough"]["smooth_s"])
        self.e = {"wrist": np.zeros(3), "turn": np.zeros(3), "motors": np.zeros(3), "angles": np.zeros(3), "seen": np.zeros(3)}
        self.aim = {kind: np.zeros(3) for kind in self.e}
        g = self.rng["fixed"].normal(0.0, 1.0, 6)
        self.fixed = np.clip(g, -2.0, 2.0) * np.array([self.c.get("fixed_off", 0.0)] * 3 + [math.radians(self.c.get("fixed_deg", 0.0))] * 3)
        self.joint_e = None
        self.told = None                                 # where the wrist was last told to be
        self.queue = []                                  # what grip said, waiting to reach the motors
        self.sent = None                                 # where the motors last moved to (they stick)

    def _wander(self, kind, top):
        """An error that wanders: about half of `top` as a rule, never more than `top`, somewhere else after `wander_s`.
        It sways, it does not jitter: it follows a wandering aim with a lag of `smooth_s` (an arm and a string have
        weight; with the aim itself as the error the wrist jumped 0.2 mm every tick, 2 m/s2 back and forth, which shook
        a thing pinched at 0.2 N loose in the air: the first passes, kept in data/grip/rough/jitter/)."""
        aim = self.keep * self.aim[kind] + math.sqrt(1.0 - self.keep ** 2) * 0.5 * top * self.rng[kind].normal(0.0, 1.0, 3)
        if kind in ("wrist", "turn", "seen"):            # a place or a turn: no further off than `top` in all
            far = float(np.linalg.norm(aim))
            aim = aim * (top / far) if far > top else aim
        else:                                            # three motors: each no further off than `top`
            aim = np.clip(aim, -top, top)
        self.aim[kind] = aim
        self.e[kind] = self.e[kind] + self.follow * (aim - self.e[kind])
        return self.e[kind]

    # ---- the thing and the motors as they really are
    def thing(self, thing):
        t = dict(thing)
        if "friction" in self.c:
            t["friction"] = t.get("friction", 0.6) * self.c["friction"]
        if "weight" in self.c:
            t["weight_g"] = t["weight_g"] * self.c["weight"]
        return t

    def world(self, w):
        h, c = w.hand, self.c
        if "strength" in c:                              # (the model is built anew for every try)
            for a in (*h.act_t, *h.act_p):
                h.m.actuator_forcerange[a] = h.m.actuator_forcerange[a] * c["strength"]
        if "speed" in c:
            h.rate = h.rate * c["speed"]
        if not any(k in c for k in ("motors_off", "motors_deg", "fixed_off", "fixed_deg", "dead_band", "dead_deg")):
            return
        me, as_told, as_driven = self, h.command, h.drive
        travel = None

        def command(cmd):                                # the motors hear grip, and stand a little off it
            as_told(cmd)
            want = np.concatenate([h.close_target, h.pos_target])
            if me.sent is None:
                me.sent = want.copy()
            band = np.array([c.get("dead_band", 0.0)] * 3 + [math.radians(c.get("dead_deg", 0.0))] * 3)
            move = np.abs(want - me.sent) > band
            me.sent = np.where(move, want, me.sent)
            h.close_target = me.sent[:3].copy()
            off = me.fixed[3:] + (me._wander("angles", math.radians(c["motors_deg"])) if c.get("motors_deg") else 0.0)
            h.pos_target = np.clip(me.sent[3:] + off, h.pos_range[:, 0], h.pos_range[:, 1])

        def drive(dt):                                   # the strings' error is a length of string, whatever pull is asked
            nonlocal travel
            as_driven(dt)
            if travel is None:
                opened, closed = getattr(h, "as_built", (h.len_open, h.len_closed))
                travel = np.abs(closed - opened)
            off = (me.fixed[:3] + me.e["motors"]) * travel
            for i, a in enumerate(h.act_t):
                h.d.ctrl[a] -= off[i]                    # (a string further in is a shorter string)

        h.command, h.drive = command, drive

    # ---- what the hand is told it senses
    def sense(self, sense):
        c = self.c
        if self.told is not None:
            sense = {**sense, "hand_told": [np.asarray(self.told[0]).tolist(), np.asarray(self.told[1]).tolist()]}
        feel = sense["feel"]
        if c.get("touch_share") or c.get("touch_N"):
            r, s, n = self.rng["touch"], c.get("touch_share", 0.0), c.get("touch_N", 0.0)
            wrong = lambda v: np.maximum(0.0, v * (1.0 + s * r.normal(0.0, 1.0, v.shape)) + n * r.normal(0.0, 1.0, v.shape))
            feel = dataclasses.replace(feel, pads=wrong(feel.pads), tips=wrong(feel.tips), pull=wrong(feel.pull))
        if c.get("joints_deg"):
            if self.joint_e is None:
                self.joint_e = math.radians(c["joints_deg"]) * np.clip(self.rng["joints"].normal(0.0, 1.0, len(feel.joints) + 3), -2.0, 2.0)
            feel = dataclasses.replace(feel, joints=feel.joints + self.joint_e[:-3], servos=feel.servos + self.joint_e[-3:])
        if feel is not sense["feel"]:
            sense = {**sense, "feel": feel}
        if c.get("seen_mm"):
            p = np.asarray(sense["thing"][0]) + self._wander("seen", c["seen_mm"] / 1000.0)
            sense = {**sense, "thing": [p.tolist(), sense["thing"][1]]}
        return sense

    # ---- what reaches the motors of what grip said
    def out(self, out):
        c = self.c
        if c.get("motors_off"):
            self._wander("motors", c["motors_off"])
        late = int(c.get("late_ticks", 0))
        if late:
            self.queue.append(out)
            out = self.queue[0] if len(self.queue) <= late else self.queue.pop(0)
        return out

    # ---- where the wrist really goes
    def wrist(self, goal, now):
        """`goal`: where the wrist is told to be by the next tick (None: nobody says, it stays as told); `now`: where
        it really stands. Answers where it really goes."""
        c = self.c
        if not (c.get("wrist_mm") or c.get("wrist_deg")):
            if goal is not None:
                self.told = None                         # exact: told and real are the same
            return goal
        if goal is not None:
            self.told = (np.asarray(goal[0], float), np.asarray(goal[1], float))
        if self.told is None:
            self.told = (np.asarray(now[0], float), np.asarray(now[1], float))
        p = self.told[0] + (self._wander("wrist", c["wrist_mm"] / 1000.0) if c.get("wrist_mm") else 0.0)
        q = _turned(self.told[1], self._wander("turn", math.radians(c["wrist_deg"]))) if c.get("wrist_deg") else self.told[1]
        return p, q


def one(job):
    import sim.run as R
    thing, k, off, place, name, trouble = job
    try:
        r = R.run(thing, off, place, rough=Rough(trouble, thing["name"], k) if trouble else None)
        keep = ("why", "took", "put_down", "pushed_mm", "slip_mm", "slip_deg", "place_mm", "lift_share")
        res = {"ok": bool(r["success"]), "lifted": bool(r.get("lifted")), **{key: r.get(key) for key in keep}}
    except Exception as e:
        res = {"ok": False, "why": f"broke: {type(e).__name__}: {e}", "lifted": False}
    return thing["name"], k, res


def pass_(name, ks, only, workers):
    from sim.examples import tries
    from sim.world.groups import things
    c, run = numbers(), tomllib.loads((ROOT / "sim" / "run.toml").read_text())
    trouble, all_ = c["trouble"][name], tries(run)
    jobs = [(t, k, *all_[k], name, trouble) for t in things() if not t.get("later") and (not only or t["name"] in only) for k in ks]
    res = {}
    with get_context("spawn").Pool(max(1, min(workers, run["check"]["workers"]))) as pool:
        for thing, k, out in pool.imap_unordered(one, jobs, chunksize=1):
            res.setdefault(thing, {})[str(k)] = out
    s = {"trouble": name, "tries": sum(len(v) for v in res.values()), "pass": sum(x["ok"] for v in res.values() for x in v.values()),
         "lifted": sum(x["lifted"] for v in res.values() for x in v.values()),
         "things_every_try": sum(all(x["ok"] for x in v.values()) for v in res.values()), "things": len(res)}
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / (f"{name}__some.json" if only else f"{name}.json")     # a few things tried: beside the whole pass, not over it
    path.write_text(json.dumps({"sum": s, "levels": trouble, "tries": res}, indent=1))
    print(f"{name:14s} {s['pass']:3d} of {s['tries']} tries pass; lifted in {s['lifted']}; {s['things_every_try']} of {s['things']} things every try", flush=True)
    for thing, v in sorted(res.items()):
        for k, x in sorted(v.items(), key=lambda kv: int(kv[0])):
            if not x["ok"]:
                print(f"      {thing} (try {k}): {x['why']}", flush=True)
    return s


def table():
    rows = []
    for name in numbers()["trouble"]:
        f = OUT / f"{name}.json"
        if f.exists():
            d = json.loads(f.read_text())
            bad = sorted(t for t, v in d["tries"].items() if not all(x["ok"] for x in v.values()))
            n = sum(len(v) for v in d["tries"].values())
            rows.append((name, sum(x["ok"] for v in d["tries"].values() for x in v.values()), n, len(d["tries"]) - len(bad), len(d["tries"]), ", ".join(bad)))
    for name, ok, n, things_ok, things_n, bad in rows:
        print(f"{name:14s} {ok:3d}/{n}  {things_ok:2d}/{things_n} things   {bad}")


def main(argv):
    import argparse
    c = numbers()
    ap = argparse.ArgumentParser()
    ap.add_argument("troubles", nargs="*")
    ap.add_argument("--only", nargs="*", default=[])
    ap.add_argument("--set", dest="named", default=None, help="a named few of rough.toml [sets], instead of --only")
    ap.add_argument("--tries", nargs="*", type=int, default=c["rough"]["tries"])
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args(argv)
    names = list(c["trouble"]) if a.troubles == ["every"] else a.troubles
    if a.named:
        a.only = list(c["sets"][a.named])
    for name in names:
        if name not in c["trouble"]:
            raise SystemExit(f"no such trouble: {name} (rough.toml has {', '.join(c['trouble'])})")
    for name in names:
        pass_(name, a.tries, a.only, a.workers)
    if a.table or not names:
        table()


if __name__ == "__main__":
    main(sys.argv[1:])
