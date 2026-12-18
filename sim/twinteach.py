"""Teaching the network with the notebook by letting it lead (robot/grip/twin.py; the owner, 2026-12-03, at night:
"let's just start the training for the new model"; his order of work: first it copies the function until it lifts
what the function lifts).

Taught only on the function's own tries, the network has never seen a moment the function is never in: one change
of step a tick too early and its notebook is one the function never wrote. Here the network is put in charge of the
hand, writing its own notebook, and at every tick the function is asked what it would do **with that notebook**: its
answer for the motors and the notebook it would hand back are what the network is taught for that moment. Because
the function keeps nothing inside, it can be asked that; what was missing was the way back from the network's row of
218 numbers to the function's notebook (`Book.overlay`).

    python sim/twinteach.py kinds          the function's notebook read off its recorded tries: what kind each entry
                                           is, which are settings and their values (kinds.json; two minutes, once,
                                           and again when grip or the things change)
    python sim/twinteach.py back [things]  a check of the way back: every recorded tick's notebook made into a row and
                                           back from the first tick's notebook alone, and the function asked both
    python sim/twinteach.py lead N [things]   turn N's tries with the network leading, the moments written out
    python sim/twinteach.py teach --turns 3   turns of teaching: lead, fit both networks on everything, try alone
    python sim/twinteach.py teach --turns 20 --until 06:30   … and no new turn that would end after that time of day

In a turn the function's answer is the one carried out for a share of the time (twin.toml [teach], less each turn,
in stretches): the hand then gets further into the job than the network alone would take it, and the network's
stretches start from every part of it. The two tries of each thing that are kept out (network.toml `held_tries`)
are never led: they stay tries it has not seen.

Each turn's networks are kept (weights_turnN.npz, weights2_turnN.npz, decide_turnN.json, tries_turnN.json); when the
turns are over the best is put back. After a turn far worse than the best, the next turn is led by the best turn's
networks again; a few such in a row end the teaching (twin.toml [teach]). The fitting uses the moments of the last
few turns only. `--until` reads the clock, to decide whether one more turn is begun and for nothing else. Everything is in
data/grip/network/twin/. Nothing random but the seed. A turn is about three quarters of an hour on 6 processes: for
the night, when the owner says so."""
import copy, json, os, shutil, subprocess, sys, tomllib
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

from robot.grip import network as N                      # noqa: E402
from robot.grip import twin as T                         # noqa: E402
from sim import twin as S                                # noqa: E402

KEPT = ("weights.npz", "weights2.npz", "decide.json", "tries.json")     # a turn's networks and what they were measured to do


def walk(v, path, leaf, box):
    """A notebook's entries by the path to each (as sim/twin.py `flat` names them): `leaf`, what each value is;
    `box`, what each holder of values is."""
    if path in S.SKIP:
        return
    if isinstance(v, dict):
        box[path] = "dict"
        for k, x in v.items():
            walk(x, f"{path}.{k}" if path else str(k), leaf, box)
    elif isinstance(v, (list, tuple, np.ndarray)):
        box[path] = "list" if isinstance(v, list) else type(v).__name__
        for i, x in enumerate(v):
            walk(x, f"{path}.{i}", leaf, box)
    else:
        leaf[path] = v


KIND = lambda v: "none" if v is None else "bool" if isinstance(v, (bool, np.bool_)) else "int" if isinstance(v, (int, np.integer)) else "str" if isinstance(v, str) else "float"


def _kinds(path):
    """One recorded try asked again: of every entry what it is, and whether it was ever empty (None)."""
    from robot.grip.grip import grip
    with np.load(path) as z:
        ticks, given = z["ticks"], json.loads(str(z["given"]))
    note, leafs, boxes, nones, least, most = {}, {}, {}, set(), {}, {}
    for row in ticks:
        _, note = grip(N.ORDERS[int(row[0])], given, S.sense_of(row), note)
        leaf, box = {}, {}
        walk(note, "", leaf, box)
        boxes.update(box)
        for k, v in leaf.items():
            kind = KIND(v)
            if kind == "none":
                nones.add(k)
                leafs.setdefault(k, "none")
            else:
                leafs[k] = kind if leafs.get(k, "none") in ("none", kind) else "float"
                if kind != "str":
                    least[k], most[k] = min(least.get(k, float(v)), float(v)), max(most.get(k, float(v)), float(v))
    return leafs, boxes, sorted(nones), least, most


def kinds(workers):
    files = sorted(S.EXAMPLES.glob("*.npz"))
    leafs, boxes, nones, least, most = {}, {}, set(), {}, {}
    with get_context("spawn").Pool(workers) as pool:
        for a, b, c, lo, hi in pool.imap(_kinds, files, chunksize=4):
            for k, kind in a.items():
                leafs[k] = kind if leafs.get(k, "none") in ("none", kind) else leafs[k] if kind == "none" else "float"
            boxes.update(b)
            nones |= set(c)
            for k in lo:
                least[k], most[k] = min(least.get(k, lo[k]), lo[k]), max(most.get(k, hi[k]), hi[k])
    how = json.loads((T.folder() / "layout_paths.json").read_text())
    settings = {k: least[k] for g in how["groups"] for k in g if k not in how["kept"]}
    assert all(least[k] == most[k] for k in settings), "an entry left out of the row as a setting is not the same everywhere"
    (T.folder() / "kinds.json").write_text(json.dumps({"leaf": leafs, "box": boxes, "none": sorted(nones), "settings": settings}, indent=1))
    odd = sorted({v for v in boxes.values()} - {"dict", "list"})
    print(f"{len(leafs)} entries in {len(boxes)} holders; {len(nones)} are empty at times; {len(settings)} settings; holders that are neither a list nor named entries: {odd or 'none'}")


class Book:
    """The function's notebook and the network's row of numbers, each made from the other.

    `row_of`: a notebook as the row (what sim/twin.py `as_rows` does for a whole try). `overlay`: the notebook the
    function would be holding if its row were another one: the entries where the two rows differ are written into
    a copy of it. Everything a row does not hold (the settings, the closing's two tables, entries that are only
    ever empty) stays as the function wrote it."""

    def __init__(self):
        lay, how = T.layout(), json.loads((T.folder() / "layout_paths.json").read_text())
        self.kinds = json.loads((T.folder() / "kinds.json").read_text())
        self.kept, self.groups, self.wordy = how["kept"], how["groups"], how["wordy"]
        self.K, self.G, self.R = len(self.kept), len(self.groups), len(lay["names"])
        self.mean, self.unit = np.asarray(lay["mean"], float), np.asarray(lay["unit"], float)
        self.place = [int(k.rsplit(".", 1)[1]) if k.startswith(S.PLACES) else -1 for k in self.kept]
        self.group_of = {k: j for j, g in enumerate(self.groups) for k in g}
        self.clocks, self.whole = set(lay["clocks"]), set(lay["whole"])
        self.tick, self.sums = T.numbers()["note"]["tick_s"], [0.0]
        every = [k for g in self.groups for k in g]
        self.tops = []                                   # of each bundle of entries that come and go together: the holders that are wholly inside it
        for g in self.groups:
            mine, tops = set(g), set()
            for k in g:
                while "." in k and all(self.group_of[e] == self.group_of[g[0]] for e in every if e.startswith(k.rsplit(".", 1)[0] + ".")):
                    k = k.rsplit(".", 1)[0]
                tops.add(k)
            self.tops.append(sorted(tops))

    def row_of(self, note, p0):
        nums, strs = {}, {}
        S.flat(note, "", nums, strs)
        r = np.zeros(self.R)
        for i, k in enumerate(self.kept):
            v = nums.get(k)
            if v is not None:
                r[i] = (v - (p0[self.place[i]] if self.place[i] >= 0 else 0.0) - self.mean[i]) / self.unit[i]
        for j, g in enumerate(self.groups):
            r[self.K + j] = float(g[0] in nums)
        at = self.K + self.G
        for k, vs in self.wordy.items():
            w = strs.get(k, "")
            r[at + vs.index(w if w in vs else "")] = 1.0
            at += len(vs)
        return r

    def count(self, n):
        """A clock that has ticked n times, as the function has it: the tick added n times (not n times the tick:
        the function leaves a step when its clock reaches a number, and the two differ in the last digit)."""
        n = int(max(0, round(n)))
        while len(self.sums) <= n:
            self.sums.append(self.sums[-1] + self.tick)
        return self.sums[n]

    def value(self, i, r, p0):
        if i in self.clocks:
            return self.count(r)
        v = r * self.unit[i] + self.mean[i] + (p0[self.place[i]] if self.place[i] >= 0 else 0.0)
        return float(round(v)) if i in self.whole else float(v)

    def put(self, note, path, v):
        """Write one entry, making the holders on the way to it if they are not there."""
        at, parts, sofar, row = note, path.split("."), "", (list, np.ndarray)
        for part, nxt in zip(parts[:-1], parts[1:]):
            sofar = f"{sofar}.{part}" if sofar else part
            key = int(part) if isinstance(at, row) else part
            if isinstance(at, list):
                at.extend([0.0] * (key + 1 - len(at)))
            child = at[key] if isinstance(at, row) else at.get(key)
            if not isinstance(child, (dict, *row)):
                kind = self.kinds["box"].get(sofar, "list" if nxt.isdigit() else "dict")
                child = {} if kind == "dict" else [] if kind == "list" else np.zeros(sum(1 for k in self.group_of if k.startswith(sofar + ".")))
                at[key] = child
            at = child
        key = int(parts[-1]) if isinstance(at, row) else parts[-1]
        if isinstance(at, list):
            at.extend([0.0] * (key + 1 - len(at)))
        if isinstance(at, np.ndarray):
            at[key] = float(v)
            return
        was = at[key] if isinstance(at, list) else at.get(key)
        kind = KIND(was) if was is not None else self.kinds["leaf"].get(path, "float")
        at[key] = v if v is None or isinstance(v, str) else bool(round(v)) if kind == "bool" else int(round(v)) if kind == "int" else float(v)

    def drop(self, note, path):
        """An entry (or a holder of entries) that is no longer there: empty where the function was seen to leave it
        empty, else gone."""
        at, parts = note, path.split(".")
        for part in parts[:-1]:
            at = (at[int(part)] if int(part) < len(at) else None) if isinstance(at, (list, np.ndarray)) else at.get(part) if isinstance(at, dict) else None
            if at is None:
                return
        if isinstance(at, dict) and parts[-1] in at:
            if path in self.kinds["none"]:
                at[parts[-1]] = None
            else:
                del at[parts[-1]]

    def overlay(self, note, a, b, p0):
        """`note` is the notebook whose row is `a`: the notebook whose row is `b` (a copy)."""
        if np.array_equal(a, b):
            return note
        note, K, G = copy.deepcopy(note), self.K, self.G     # (a copy keeps `way.fn` and `fn` one and the same thing)
        was, now = a[K:K + G] >= 0.5, b[K:K + G] >= 0.5
        for j in np.flatnonzero(was & ~now):
            for top in self.tops[j]:
                self.drop(note, top)
        new = set(np.flatnonzero(~was & now).tolist())
        for i, k in enumerate(self.kept):
            j = self.group_of[k]
            if now[j] and (j in new or a[i] != b[i]):
                self.put(note, k, self.value(i, b[i], p0))
        for j in new:                                    # the settings that come with a bundle of entries
            for k in self.groups[j]:
                if k in self.kinds["settings"]:
                    self.put(note, k, self.kinds["settings"][k])
        at = K + G
        for k, vs in self.wordy.items():
            wa, wb = vs[int(np.argmax(a[at:at + len(vs)]))], vs[int(np.argmax(b[at:at + len(vs)]))]
            at += len(vs)
            if wa != wb:
                if wb == "":
                    self.drop(note, k)
                else:
                    self.put(note, k, None if wb == "<none>" else wb)
        return note


def _back(path):
    """A check of the way back, harder than the teaching needs: every tick's notebook of one recorded try is made
    into a row and back **from the first tick's notebook alone**, and the function is asked with both. -> (ticks,
    ticks where the function's answer and its next notebook are the same, ticks where it could not go on, why)."""
    from robot.grip.grip import grip
    B, lay = Book(), T.layout()
    with np.load(path) as z:
        ticks, given = z["ticks"], json.loads(str(z["given"]))
    p0 = np.asarray(S._first(path)[0], float)
    note, first, same, broke, whys = {}, None, 0, 0, {}
    for row in ticks:
        s, order = S.sense_of(row), N.ORDERS[int(row[0])]
        o, after = grip(order, given, s, note)
        if first is None:
            first = (after, B.row_of(after, p0))
        elif note:
            try:
                made = B.overlay(first[0], first[1], B.row_of(note, p0), p0)
                o2, after2 = grip(order, given, s, made)
                d = np.abs(N.answer(o2, s) - N.answer(o, s)).max()
                d2 = np.abs((B.row_of(after2, p0) - B.row_of(after, p0)) / np.asarray(lay["scale"])).max()
                same += bool(d < 1e-6 and d2 < 1e-6)
                if not (d < 1e-6 and d2 < 1e-6):
                    whys["another answer in step " + str(note.get("step"))] = whys.get("another answer in step " + str(note.get("step")), 0) + 1
            except Exception as e:
                broke += 1
                why = f"{type(e).__name__}: {e}"[:80]
                whys[why] = whys.get(why, 0) + 1
        note = after
    return path.name, len(ticks) - 1, same, broke, whys


def back(names, workers):
    from sim.examples import slug
    files = [f for f in sorted(S.EXAMPLES.glob("*.npz")) if (not names and f.stem.endswith(("__00", "__03"))) or f.stem.rsplit("__", 1)[0] in {slug(n) for n in names}]
    n = same = broke = 0
    whys = {}
    with get_context("spawn").Pool(workers) as pool:
        for name, a, b, c, w in pool.imap(_back, files, chunksize=2):
            n, same, broke = n + a, same + b, broke + c
            for k, v in w.items():
                whys[k] = whys.get(k, 0) + v
            if b < a:
                print(f"  {name:36s} {b} of {a} the same, {c} where the function could not go on", flush=True)
    print(f"the way back, from the first tick's notebook alone: {same} of {n} ticks give the same answer and the same next notebook; the function could not go on in {broke}")
    for k, v in sorted(whys.items(), key=lambda kv: -kv[1])[:12]:
        print(f"  {v:7d}  {k}")


def each(fn, jobs, workers, wait_s):
    """Every job's answer, in order; None for one that did not come back (a try that breaks the physics engine kills
    its process, and its answer never comes: the others go on)."""
    os.environ.update(VECLIB_MAXIMUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")    # (one thread a process: the computer runs hot)
    with get_context("spawn").Pool(workers) as pool:
        waiting = [(job, pool.apply_async(fn, (job,))) for job in jobs]
        for job, r in waiting:
            try:
                yield job, r.get(timeout=wait_s)
            except Exception as e:
                print(f"  no answer from {job[0]['name']} try {job[1]}: {type(e).__name__}", flush=True)
                yield job, None


def led(job):
    """One try with the network leading and the function asked beside it with the network's own notebook."""
    import sim.run as R
    from robot.grip.grip import grip
    from sim.examples import slug
    thing, k, away, place, turn, share, stretch, seed = job
    B, lay, w, w2 = Book(), T.layout(), T.weights(), T.weights("weights2.npz")
    A, RN, decided, dead_most = T.ANSWER, len(lay["names"]), lay["decided"], T.numbers()["teach"]["no_answer_most_ticks"]
    rng = np.random.default_rng([seed, turn, k, sum(thing["name"].encode())])
    xs, ys, st = [], [], {"fn": True, "left": 0, "ticks": 0, "lost": 0, "dead": 0, "dead_now": 0, "odd": 0, "by_fn": 0, "whys": {}}

    def both(order, given, sense, note):
        note = T.seen(note, order, sense)
        p0 = np.asarray(note["seen0"][0], float)
        row = np.asarray(note["row"], float) if "row" in note else np.asarray(lay["empty"], float)
        its_note = note.get("fn_note", {})               # the function's notebook that says what the row says
        st["ticks"] += 1
        if st["left"] <= 0:                              # who leads the next stretch
            st["fn"], st["left"] = bool(rng.random() < share), int(rng.geometric(1.0 / stretch))
        st["left"] -= 1
        o = None
        for again in (False, True):
            try:
                o, after_note = grip(order, given, sense, its_note)
                its = B.row_of(after_note, p0)
                break
            except Exception as e:                       # a notebook the function cannot go on from: nothing to teach at this moment
                if again or "good" not in note:
                    break
                st["lost"] += 1
                why = f"{T.step_of(row, lay)}: {type(e).__name__}: {e}"[:90]
                st["whys"][why] = st["whys"].get(why, 0) + 1
                # … so back to the last notebook the function wrote itself, and the function leads the next stretch:
                # the try goes on, and the network gets to lead again from further into the job
                its_note = note["good"]
                row = B.row_of(its_note, p0)
                st["fn"], st["left"] = True, int(rng.geometric(1.0 / stretch))
        x = T.asked(order, N.thing_row(given), sense, note["seen0"], row)
        after = T.decided(row, N.forward(w, x).astype(float), lay)
        y = N.forward(w2, np.concatenate([x, after])).astype(float)
        mine = T.bounded(row + y[A:A + RN], lay)
        mine[decided] = after
        out = N.said(y[:A], sense)
        out["says"] = "the network with the notebook, taught: " + T.step_of(mine, lay)
        if o is None:                                    # the function cannot go on even from there: the network goes on alone
            st["dead"] += 1
            st["dead_now"] += 1
            if st["dead_now"] > dead_most:               # … and not for long: nothing more can be taught from this try
                raise RuntimeError("the function cannot go on from the network's notebook")
            try:
                its_note = B.overlay(its_note, row, mine, p0)
            except Exception:
                st["odd"] += 1
            note.update(row=mine.tolist(), fn_note=its_note, step=T.step_of(mine, lay))
            return out, note
        xs.append(x.astype(np.float32))
        ys.append(np.concatenate([N.answer(o, sense), S.answered(row[None], its[None], lay)[0]]).astype(np.float32))
        note["good"], st["dead_now"] = after_note, 0
        if st["fn"]:                                     # this stretch the function's answer is the one carried out, and its notebook kept
            st["by_fn"] += 1
            note.update(row=its.tolist(), fn_note=after_note, step=T.step_of(its, lay))
            return {**o, "says": "the function, beside the network"}, note
        try:
            after_note = B.overlay(after_note, its, mine, p0)
        except Exception:
            st["odd"] += 1
        note.update(row=mine.tolist(), fn_note=after_note, step=T.step_of(mine, lay))
        return out, note

    R.grip = both
    try:
        r = R.run(thing, away, place)
        ok, lifted = bool(r["success"]), bool(r.get("lifted"))
    except Exception:                                    # (a network may tell the hand something the run cannot carry out)
        ok = lifted = False
    finally:
        R.grip = grip
    out = T.folder() / "lead" / f"turn{turn}"
    out.mkdir(parents=True, exist_ok=True)
    if xs:
        np.savez(out / f"{slug(thing['name'])}__{k:02d}.npz", x=np.array(xs), y=np.array(ys))
    return {"taught": len(xs), **st, "ok": ok, "lifted": lifted}


def _jobs(names, keep):
    from sim.examples import tries
    from sim.world.groups import things
    c = tomllib.loads((ROOT / "sim" / "run.toml").read_text())
    chosen = [t for t in things() if not t.get("later") and (not names or t["name"] in names)]
    return [(t, k, away, place) for t in chosen for k, (away, place) in enumerate(tries(c)) if keep(k)], c["check"]["workers"]


def lead(turn, names, workers):
    t, held = T.numbers()["teach"], N.numbers()["train"]["held_tries"]
    share = t["function_share"][min(turn, len(t["function_share"])) - 1]
    jobs, most = _jobs(names, lambda k: k not in held)
    jobs = [(*j, turn, share, t["stretch_ticks"], T.numbers()["net"]["seed"]) for j in jobs]
    out = T.folder() / "lead" / f"turn{turn}"
    if out.exists():
        shutil.rmtree(out)
    by, total, whys = {}, {"taught": 0, "ticks": 0, "lost": 0, "dead": 0, "odd": 0, "by_fn": 0, "ok": 0, "lifted": 0, "tries": 0}, {}
    for job, r in each(led, jobs, min(workers, most), t["try_wait_s"]):
        name = job[0]["name"]
        by.setdefault(name, []).append(r)
        if len(by[name]) == sum(1 for j in jobs if j[0]["name"] == name):
            v = [x for x in by[name] if x]
            print(f"{name:24s} {sum(x['ticks'] for x in v):6d} ticks, the function led {sum(x['by_fn'] for x in v):6d}, set back {sum(x['lost'] for x in v):4d} times; "
                  f"lifted {sum(x['lifted'] for x in v):2d}, passed {sum(x['ok'] for x in v):2d} of {len(by[name])}", flush=True)
            for key in total:
                total[key] += len(by[name]) if key == "tries" else sum(x[key] for x in v)
            for x in v:
                for why, n in x["whys"].items():
                    whys[why] = whys.get(why, 0) + n
    files = sorted(out.glob("*.npz"))
    parts = [np.load(f) for f in files]
    for key in ("x", "y"):
        np.save(T.folder() / f"{key}_turn{turn}.npy", np.concatenate([p[key] for p in parts]))
    np.save(T.folder() / f"len_turn{turn}.npy", np.array([len(p["x"]) for p in parts]))
    print(f"→ turn {turn}, the function leading {share:.0%} of the time: {total['taught']} moments to teach from {total['tries']} tries "
          f"({total['ticks']} ticks, the function leading {total['by_fn']}; set back to the function's own notebook {total['lost']} times, {total['dead']} ticks with no answer); "
          f"with the two leading together {total['lifted']} lifted, {total['ok']} passed")
    for why, n in sorted(whys.items(), key=lambda kv: -kv[1])[:10]:
        print(f"  {n:7d}  {why}")
    return {**total, "function_share": share, "could_not_go_on": dict(sorted(whys.items(), key=lambda kv: -kv[1])[:10])}


def tried(job):
    """One try with the network alone in the function's place (sim/twin.py `tried`)."""
    return S.tried(job)[2]


def try_all(names, workers):
    jobs, most = _jobs(names, lambda k: True)
    res = {}
    for job, r in each(tried, jobs, min(workers, most), T.numbers()["teach"]["try_wait_s"]):
        name = job[0]["name"]
        res.setdefault(name, []).append(r or {"ok": False, "why": "broke: no answer", "lifted": False, "pushed_mm": None})
        if len(res[name]) == 14:
            v = res[name]
            print(f"{name:24s} {sum(x['ok'] for x in v):2d}/{len(v)}  lifted {sum(x['lifted'] for x in v):2d}  {''.join('.' if x['ok'] else 'l' if x['lifted'] else 'x' for x in v)}", flush=True)
    path = T.folder() / "tries.json"
    known = json.loads(path.read_text()) if path.exists() and names else {}
    known.update(res)
    path.write_text(json.dumps(known, indent=1))
    return known


def stands(turn, tries, more=None):
    """Where the network stands alone in the function's place: the tries it was taught on and the tries kept out, apart."""
    held = N.numbers()["train"]["held_tries"]
    part = lambda keep: {"tries": sum(1 for v in tries.values() for k in range(len(v)) if keep(k)),
                         "lifted": sum(bool(x["lifted"]) for v in tries.values() for k, x in enumerate(v) if keep(k)),
                         "passed": sum(bool(x["ok"]) for v in tries.values() for k, x in enumerate(v) if keep(k))}
    return {"turn": turn, "things": len(tries), "every_try": sum(1 for v in tries.values() if all(x["ok"] for x in v)),
            "lifted_every_try": sum(1 for v in tries.values() if all(x["lifted"] for x in v)),
            "taught_tries": part(lambda k: k not in held), "kept_out": part(lambda k: k in held), **(more or {})}


SCORE = lambda s: (s["taught_tries"]["passed"] + s["kept_out"]["passed"], s["taught_tries"]["lifted"] + s["kept_out"]["lifted"])
turned = lambda f, turn: T.folder() / f"{Path(f).stem}_turn{turn}{Path(f).suffix}"


def teach(turns, workers, until=None):
    import time
    path, t, bad, took = T.folder() / "turns.json", T.numbers()["teach"], 0, 0.0
    done = json.loads(path.read_text()) if path.exists() else []
    say = lambda s: print(f"turn {s['turn']}: alone it passes {SCORE(s)[0]} and lifts {SCORE(s)[1]} of {s['taught_tries']['tries'] + s['kept_out']['tries']} tries "
                          f"(kept out: {s['kept_out']['passed']} and {s['kept_out']['lifted']} of {s['kept_out']['tries']}); {s['every_try']} of {s['things']} things every try", flush=True)
    if not done:                                         # where it stands before any turn
        done.append(stands(0, try_all([], workers)))
        for f in KEPT:
            shutil.copy(T.folder() / f, turned(f, 0))
        path.write_text(json.dumps(done, indent=1))
        say(done[-1])
    base = int(np.load(T.folder() / "len.npy").sum())
    for _ in range(turns):
        turn, began = done[-1]["turn"] + 1, time.time()
        if until is not None:                            # (the clock only says whether one more turn is begun)
            now = time.localtime()
            left = ((until[0] - now.tm_hour) * 60 + until[1] - now.tm_min) % (24 * 60) * 60
            if left > 12 * 3600 or left < took * 1.1:
                print(f"no turn {turn}: it would not be done by {until[0]:02d}:{until[1]:02d}", flush=True)
                break
        try:
            more = lead(turn, [], workers)
            rows = base + sum(int(np.load(f).sum()) for f in T.folder().glob("len_turn*.npy"))
            times = max(t["times_least"], round(T.numbers()["train"]["epochs"] * base / rows))     # (as many steps as the first fitting took, not more: the examples pile up)
            subprocess.run([str(ROOT / N.numbers()["train"]["python"]), str(ROOT / "sim" / "twinfit.py"), str(times)], check=True)
            done.append(stands(turn, try_all([], workers), {"led": more, "times_through": times}))
        except Exception as e:                           # (a turn that breaks must not leave half-taught networks in place)
            print(f"turn {turn} broke and is left out: {type(e).__name__}: {e}", flush=True)
            for f in T.folder().glob(f"*_turn{turn}.npy"):
                f.unlink()
            break
        for f in KEPT:
            shutil.copy(T.folder() / f, turned(f, turn))
        path.write_text(json.dumps(done, indent=1))
        say(done[-1])
        took = max(took, time.time() - began)
        print(f"turn {turn} took {(time.time() - began) / 60:.0f} minutes", flush=True)
        best = max(done, key=lambda s: (*SCORE(s), s["turn"]))
        if SCORE(done[-1])[1] < t["stop_under"] * SCORE(best)[1]:
            bad += 1
            if bad >= t["bad_turns_most"]:
                print(f"stopped after turn {turn}: {bad} turns in a row lift far fewer tries than turn {best['turn']}", flush=True)
                break
            print(f"turn {turn} lifts far fewer tries than turn {best['turn']}: the next turn is led by turn {best['turn']}'s networks", flush=True)
            for f in KEPT:
                shutil.copy(turned(f, best["turn"]), T.folder() / f)
        else:
            bad = 0
    best = max(done, key=lambda s: (*SCORE(s), s["turn"]))
    for f in KEPT:
        shutil.copy(turned(f, best["turn"]), T.folder() / f)
    print(f"the networks kept are turn {best['turn']}'s: {SCORE(best)[0]} tries passed, {SCORE(best)[1]} lifted", flush=True)


def main(argv):
    workers = tomllib.loads((ROOT / "sim" / "run.toml").read_text())["check"]["workers"]
    what, rest = (argv[0] if argv else ""), argv[1:]
    if what == "kinds":
        kinds(workers)
    elif what == "back":
        back(rest, workers)
    elif what == "lead":
        lead(int(rest[0]), rest[1:], workers)
    elif what == "try":
        s = stands(-1, try_all(rest, workers))
        print(json.dumps(s))
    elif what == "teach":
        until = [int(v) for v in rest[rest.index("--until") + 1].split(":")] if "--until" in rest else None
        teach(int(rest[rest.index("--turns") + 1]) if "--turns" in rest else 1, workers, until)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
