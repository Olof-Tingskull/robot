"""What happened in a run, read from the simulation's own forces and motions instead of from a picture.

A run is filmed for people. For the one who has to work out why a grip fails, a film is a poor instrument: where a
part presses, how hard, how near the thing is to slipping, and which way it turns are all in the simulation's data,
exactly. `Story` listens to a run tick by tick and keeps, for every contact between the hand and the thing: which
part of the hand, where on the thing, the push and the rub. From that it writes

    moments   the hold at the times that matter (the hold begins, just off the table, carried, just before letting
              go): who presses where and how hard, how much of the skin's friction is used, how far the two sides'
              presses are from being opposite (in height: the thing rolls; along the thing: it swings round)
    events    in order, in plain words: the first touch, how far the thing was pushed before both sides had it,
              when it left the table, how it turned in the hand and about which way, a side that stopped pressing,
              a drop, which side let go first, and what the thing did after the last touch
    numbers   a few measures of the whole run to compare runs by

Everything here is simulation data (the owner, 2026-10-25: never "truth"). It is for investigating; grip itself
never sees it. `draw` makes the force drawing: the thing seen end on and from above, every press an arrow."""
import math

import mujoco
import numpy as np

PARTS = ("index", "middle", "ring", "little", "thumb", "palm")
TOUCH_N = 0.05          # a press under this is not counted as touching
EVERY = 2               # every second tick is kept (20 ms)


def _unit(v):
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-12 else v * 0.0


class Story:
    def __init__(self, thing):
        self.thing = thing
        d = [float(x) for x in thing["size_mm"]]
        self.size = [d[0], d[0], d[1]] if thing["shape"] == "cylinder" else d
        self.rows, self.k = [], 0

    # ---- listening
    def frame(self, w, label):
        self.k += 1
        if self.k % EVERY:
            return
        m, d = w.m, w.d
        pos, quat = w.thing_pose()
        rot = d.geom_xmat[sorted(w.thing_geoms)[0]].reshape(3, 3).copy()      # (the shape's own turn: a lying cylinder is a turned shape in an unturned body)
        hp, hq = w.hand.pose()
        f6, touches, table, hand_table = np.zeros(6), [], 0.0, []
        for i in range(d.ncon):
            c = d.contact[i]
            g1, g2 = int(c.geom1), int(c.geom2)
            if w.table in (g1, g2):
                other = g2 if g1 == w.table else g1
                mujoco.mj_contactForce(m, d, i, f6)
                if other in w.thing_geoms:
                    table += float(f6[0])
                elif other in w.hand.geoms and f6[0] > TOUCH_N:
                    hand_table.append(PARTS[w.hand.geoms[other]])
                continue
            if g1 in w.hand.geoms and g2 in w.thing_geoms:
                g, sign = g1, 1.0
            elif g2 in w.hand.geoms and g1 in w.thing_geoms:
                g, sign = g2, -1.0
            else:
                continue
            mujoco.mj_contactForce(m, d, i, f6)
            if f6[0] <= 0.0:
                continue
            fr = c.frame.reshape(3, 3)
            force = sign * (fr.T @ f6[:3])                       # on the thing, world
            push = sign * fr[0] * float(f6[0])                   # its part square to the surfaces
            touches.append({"part": PARTS[w.hand.geoms[g]], "link": w.geom_name(g), "at": np.array(c.pos), "force": force,
                            "push": float(f6[0]), "rub": float(np.linalg.norm(f6[1:3])), "mu": float(c.friction[0]), "into": _unit(push)})
        feel = w.hand.feel()
        self.rows.append({"t": float(w.t), "label": label, "pos": pos.copy(), "rot": rot, "hand": (hp.copy(), np.array(hq)),
                          "touches": touches, "table": table, "hand_table": sorted(set(hand_table)),
                          "joints": np.array(feel.joints), "pull": np.array(feel.pull)})

    # ---- reading
    def _sides(self, row):
        """The thumb's side and the fingers' side of one moment: each side's whole force, where it acts, how hard."""
        out = {}
        for name, parts in (("thumb", ("thumb",)), ("fingers", PARTS[:4]), ("palm", ("palm",))):
            ts = [c for c in row["touches"] if c["part"] in parts and c["push"] >= TOUCH_N]
            if not ts:
                continue
            push = sum(c["push"] for c in ts)
            out[name] = {"push": push, "force": sum(c["force"] for c in ts), "at": sum(c["at"] * c["push"] for c in ts) / push,
                         "into": _unit(sum(c["into"] * c["push"] for c in ts)),
                         "use": sum(c["rub"] for c in ts) / max(1e-9, sum(c["mu"] * c["push"] for c in ts)),
                         "each": {p: sum(c["push"] for c in ts if c["part"] == p) for p in parts if any(c["part"] == p for c in ts)},
                         "links": sorted({c["link"] for c in ts})}
        return out

    def _long(self, row):
        """The way the thing's longest measurement points (world), or None if it has none."""
        s = self.size
        i = int(np.argmax(s))
        return row["rot"][:, i] if s[i] > 1.25 * sorted(s)[1] else None

    def moment(self, row, since=None):
        """One moment of a hold, in numbers a person can check against the film."""
        sides, up = self._sides(row), np.array([0.0, 0.0, 1.0])
        low = float(row["pos"][2]) - self._half_height(row)
        out = {"t": round(row["t"], 2), "off_table": row["table"] < TOUCH_N, "hand_on_table": row["hand_table"]}
        for name, s in sides.items():
            out[name] = {"N": round(s["push"], 2), "up_mm": round(1000 * (float(s["at"][2]) - low), 1),
                         "lifts_N": round(float(s["force"] @ up), 2), "friction_used": round(min(9.99, s["use"]), 2),
                         "each_N": {k: round(v, 2) for k, v in s["each"].items()}, "with": s["links"]}
        if "thumb" in sides and "fingers" in sides:
            t, f = sides["thumb"], sides["fingers"]
            across = _unit((f["at"] - t["at"]) * np.array([1.0, 1.0, 0.0]))
            along = np.cross(up, across)
            out["opposite"] = {"height_apart_mm": round(1000 * float((f["at"] - t["at"]) @ up), 1),
                               "along_apart_mm": round(1000 * float((f["at"] - t["at"]) @ along), 1),
                               "thumb_under_deg": round(math.degrees(math.asin(float(np.clip(t["into"] @ up, -1, 1)))), 0),
                               "fingers_under_deg": round(math.degrees(math.asin(float(np.clip(f["into"] @ up, -1, 1)))), 0)}
        if since is not None:
            out["turned"] = self.turned(since, row)
            out["moved_in_hand_mm"] = round(1000 * float(np.linalg.norm(self._in_hand(row) - self._in_hand(since))), 1)
        return out

    def _half_height(self, row):
        """How far the thing's lowest point is below its middle now (m), from its measurements and how it is turned."""
        s, r = np.array(self.size) / 2000.0, row["rot"]
        if self.thing["shape"] == "cuboid":
            return float(np.abs(r[2, :]) @ s)
        if self.thing["shape"] == "cylinder":
            return float(abs(r[2, 2]) * s[2] + math.hypot(r[2, 0], r[2, 1]) * s[0])
        return float(np.linalg.norm(r[2, :] * s))

    def _in_hand(self, row):
        hp, hq = row["hand"]
        r = np.zeros(9)
        mujoco.mju_quat2Mat(r, hq)
        return r.reshape(3, 3).T @ (row["pos"] - hp)

    def turned(self, a, b):
        """How the thing turned in the hand from moment a to b: degrees in all, and about which way."""
        ra, rb = self._hand_rot(a).T @ a["rot"], self._hand_rot(b).T @ b["rot"]
        dr = rb @ ra.T                                           # in the hand's frame
        angle = math.degrees(math.acos(float(np.clip((np.trace(dr) - 1) / 2, -1, 1))))
        if angle < 0.3:
            return {"deg": round(angle, 1), "how": "not at all"}
        axis = _unit(np.array([dr[2, 1] - dr[1, 2], dr[0, 2] - dr[2, 0], dr[1, 0] - dr[0, 1]]))
        axis = self._hand_rot(b) @ axis                          # world
        long, up = self._long(b), np.array([0.0, 0.0, 1.0])
        if long is None:
            share = {"swung round (seen from above)": abs(axis @ up), "tipped over": math.hypot(axis[0], axis[1])}
        else:
            third = _unit(np.cross(up, long))
            share = {"rolled about its own length": abs(axis @ long), "swung round (seen from above)": abs(axis @ up),
                     "dipped one end": abs(axis @ third)}
        return {"deg": round(angle, 1), "how": max(share, key=share.get), "shares": {k: round(float(v), 2) for k, v in share.items()}}

    def _hand_rot(self, row):
        r = np.zeros(9)
        mujoco.mju_quat2Mat(r, row["hand"][1])
        return r.reshape(3, 3)

    def tell(self):
        """The run as events in order (plain words), the moments that matter, and a few numbers."""
        rows = self.rows
        if not rows:
            return {"events": ["Nothing was recorded."], "moments": {}, "numbers": {}}
        ev, first = [], rows[0]
        say = lambda row, text: ev.append(f"{row['t']:.2f} s: {text}")
        side_of = lambda c: "thumb" if c["part"] == "thumb" else "palm" if c["part"] == "palm" else "fingers"
        low0 = float(first["pos"][2]) - self._half_height(first)
        where = lambda row, c: f"{1000 * (float(c['at'][2]) - (float(row['pos'][2]) - self._half_height(row))):.0f} mm up its {1000 * 2 * self._half_height(row):.0f} mm"

        # the take: first touches, the push across the table, both sides on
        seen, both, hold, lifted_early = set(), None, None, False
        for row in rows:
            if row["label"] != "take":
                hold = hold or row
                break
            for c in row["touches"]:
                s = side_of(c)
                if c["push"] >= TOUCH_N and s not in seen:
                    seen.add(s)
                    moved = 1000 * float(np.linalg.norm((row["pos"] - first["pos"])[:2]))
                    say(row, f"the {c['part'] if s == 'fingers' else s} touches it first on that side, {where(row, c)}, with its {c['link'].replace('_', ' ')}"
                             + (f"; it has already been pushed {moved:.0f} mm" if moved >= 1 else ""))
            if both is None and {"thumb", "fingers"} <= seen:
                both = row
                moved = 1000 * float(np.linalg.norm((row["pos"] - first["pos"])[:2]))
                say(row, f"both sides have it; pushed {moved:.0f} mm across the table by then")
            if not lifted_early and row["table"] < TOUCH_N and row["touches"] and float(row["pos"][2]) - float(first["pos"][2]) >= 0.001:
                lifted_early = True
                say(row, f"it is squeezed up off the table before the lift ({1000 * (float(row['pos'][2]) - float(first['pos'][2])):.0f} mm)")
            if row["hand_table"] and "table" not in seen:
                seen.add("table")
                say(row, f"the hand stands on the table with its {', '.join(row['hand_table'])}")
        moments = {}
        if hold is None:
            say(rows[-1], "the take never ended")
            return {"events": ev, "moments": moments, "numbers": {}}
        pushed = 1000 * float(np.linalg.norm((hold["pos"] - first["pos"])[:2]))
        moments["the hold begins"] = self.moment(hold)
        m0 = moments["the hold begins"]
        say(hold, "the hold begins: " + self._hold_words(m0) + f"; pushed {pushed:.0f} mm in all, turned {self.turned(first, hold)['deg']:.0f} degrees on the table")

        # the lift and the carry: leaving the table, turning in the hand, a side letting go, a drop
        off, dropped, worst = None, None, (0.0, hold)
        lost = {s for s in ("thumb", "fingers") if s not in self._sides(hold)}       # (a side that never pressed is not "lost")
        carried = [r for r in rows if r["label"] == "hold"]
        for row in carried:
            if off is None and row["table"] < TOUCH_N and float(row["pos"][2]) - float(hold["pos"][2]) > 0.002:
                off = row
            if off is not None and dropped is None:
                sides = self._sides(row)
                for s in ("thumb", "fingers"):
                    if s not in sides and s not in lost:
                        lost.add(s)
                        say(row, f"the {s} no longer press it")
                if not sides:
                    dropped = row
                    say(row, "it is out of the hand")
                t = self.turned(hold, row)["deg"]
                if t > worst[0]:
                    worst = (t, row)
        if off is None:
            say(carried[-1] if carried else hold, "it never leaves the table")
        else:
            just = next((r for r in carried if r["t"] >= off["t"] + 0.25), off)
            moments["just off the table"] = self.moment(just, hold)
            mj = moments["just off the table"]
            say(off, "it leaves the table; a quarter of a second later: " + self._hold_words(mj)
                     + f"; it has {self._turn_words(mj['turned'])} and moved {mj['moved_in_hand_mm']:.0f} mm in the hand")
            if dropped is None and carried:
                last = carried[-1]
                moments["just before it is put down"] = self.moment(last, hold)
                ml = moments["just before it is put down"]
                say(last, f"carried: in all it has {self._turn_words(ml['turned'])} and moved {ml['moved_in_hand_mm']:.0f} mm in the hand; " + self._hold_words(ml))

        # letting go: which side leaves first, and what the thing does after the last touch
        down = [r for r in rows if r["label"] not in ("take", "hold")]
        numbers = {"pushed_mm": round(pushed, 1)}
        if down and dropped is None and off is not None:
            gone, last_touch, last_part = {}, None, None
            for row in down:
                sides = self._sides(row)
                for s in ("thumb", "fingers"):
                    if s not in sides and s not in gone and s not in lost:
                        gone[s] = row
                if row["touches"]:
                    last_touch = row
                    last_part = max(row["touches"], key=lambda c: c["push"])["part"]
            if len(gone) == 2:
                a, b = sorted(gone, key=lambda s: gone[s]["t"])
                gap = gone[b]["t"] - gone[a]["t"]
                say(gone[a], f"the {a} let go first" + (f", the {b} {gap:.2f} s later" if gap >= 0.04 else f" and the {b} with them"))
            if last_touch is not None:
                after = next((r for r in down if r["t"] >= last_touch["t"] + 0.15), down[-1])
                speed = 1000 * float(np.linalg.norm((after["pos"] - last_touch["pos"])[:2])) / max(0.02, after["t"] - last_touch["t"])
                end = down[-1]
                ran = 1000 * float(np.linalg.norm((end["pos"] - last_touch["pos"])[:2]))
                numbers.update(speed_after_mm_s=round(speed, 0), ran_mm=round(ran, 0), last_touch=last_part)
                say(last_touch, f"the last touch is the {last_part}'s; just after it the thing moves {speed:.0f} mm a second"
                                + (f" and it ends {ran:.0f} mm from where it was let go" if ran >= 3 else " and it stays where it was let go"))
        numbers.update(turned_at_most_deg=round(worst[0], 1), dropped=dropped is not None, never_lifted=off is None)
        return {"events": ev, "moments": moments, "numbers": numbers}

    @staticmethod
    def _turn_words(t):
        return "not turned" if t["deg"] < 0.3 else f"{t['how']} {t['deg']:.0f} degrees"

    def _hold_words(self, m):
        bits = []
        for s in ("thumb", "fingers", "palm"):
            if s in m:
                x = m[s]
                who = "the " + s
                if s == "fingers":
                    who = "the fingers (" + ", ".join(f"{k} {v:.1f}" for k, v in x["each_N"].items()) + ")"
                bits.append(f"{who} press {x['N']:.1f} N {x['up_mm']:.0f} mm up, carrying {x['lifts_N']:+.1f} N of it, {100 * x['friction_used']:.0f} % of the skin's hold used")
        if "opposite" in m:
            o = m["opposite"]
            bits.append(f"the two presses are {abs(o['height_apart_mm']):.0f} mm apart in height and {abs(o['along_apart_mm']):.0f} mm apart along it; "
                        f"the thumb's press points {o['thumb_under_deg']:+.0f} degrees and the fingers' {o['fingers_under_deg']:+.0f} degrees above level")
        if m.get("hand_on_table"):
            bits.append("the hand stands on the table with its " + ", ".join(m["hand_on_table"]))
        return "; ".join(bits) if bits else "nothing presses it"


def draw(story, path, moments=("the hold begins", "just off the table", "just before it is put down")):
    """The force drawing: for each of the moments that matter, the thing seen end on (level with the table, looking
    along the fingers' row) and from above, with every press on it drawn as an arrow from where it acts: the thumb
    red, the fingers blue, the palm green; an arrow's length is its force."""
    from PIL import Image, ImageDraw
    told = story.tell()
    rows = {name: next((r for r in story.rows if abs(r["t"] - m["t"]) < 0.011), None) for name, m in told["moments"].items() if name in moments}
    rows = {k: v for k, v in rows.items() if v is not None}
    if not rows:
        return None
    W, H, PXMM, PXN = 360, 300, 2.2, 28.0
    span = max(story.size)
    PXMM = min(2.6, 150.0 / max(40.0, span * 0.75))
    img = Image.new("RGB", (W * len(rows), 2 * H + 24), (250, 248, 244))
    dr = ImageDraw.Draw(img)
    colour = {"thumb": (200, 50, 40), "palm": (40, 140, 70)}
    up = np.array([0.0, 0.0, 1.0])
    for k, (name, row) in enumerate(rows.items()):
        sides = story._sides(row)
        if "thumb" in sides and "fingers" in sides:
            across = _unit((sides["fingers"]["at"] - sides["thumb"]["at"]) * np.array([1.0, 1.0, 0.0]))
        else:
            hr = story._hand_rot(row)
            across = _unit(hr[:, 2] * np.array([1.0, 1.0, 0.0]) * -1.0)
        along = np.cross(up, across)
        mid = row["pos"]
        x0 = k * W
        dr.text((x0 + 8, 4), f"{name}  ({row['t']:.2f} s)", fill=(40, 40, 40))
        for view, (ax, ay, oy) in enumerate(((across, up, 24 + H * 0.62), (across, along, 24 + H + H * 0.5))):
            cx, cy = x0 + W / 2, oy
            pt = lambda p: (cx + PXMM * 1000 * float((p - mid) @ ax), cy - PXMM * 1000 * float((p - mid) @ ay))
            # the thing's outline: its corners (a box) or its rim (round), turned as it is
            s, r = np.array(story.size) / 2000.0, row["rot"]
            if story.thing["shape"] == "cuboid":
                cs = [mid + r @ (s * np.array([a, b, c])) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
                edges = [(i, j) for i in range(8) for j in range(i + 1, 8) if bin(i ^ j).count("1") == 1]
                for i, j in edges:
                    dr.line([pt(cs[i]), pt(cs[j])], fill=(120, 130, 150), width=1)
            else:
                ring = [np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 37)]
                if story.thing["shape"] == "cylinder":
                    for z in (-s[2], s[2]):
                        dr.line([pt(mid + r @ np.array([s[0] * c[0], s[0] * c[1], z])) for c in ring], fill=(120, 130, 150), width=1)
                    for c in ring[::9]:
                        dr.line([pt(mid + r @ np.array([s[0] * c[0], s[0] * c[1], -s[2]])), pt(mid + r @ np.array([s[0] * c[0], s[0] * c[1], s[2]]))], fill=(170, 176, 190), width=1)
                else:
                    for i, j in ((0, 1), (0, 2), (1, 2)):
                        dr.line([pt(mid + r @ (np.eye(3)[i] * s[i] * c[0] + np.eye(3)[j] * s[j] * c[1])) for c in ring], fill=(120, 130, 150), width=1)
            if view == 0:                                            # the table, where it is
                table = float(story.rows[0]["pos"][2]) - story._half_height(story.rows[0])
                yt = cy + PXMM * 1000 * (float(mid[2]) - table)
                if yt < 24 + H - 4:                                      # (far below a carried thing it is off this view)
                    dr.line([(x0 + 10, yt), (x0 + W - 10, yt)], fill=(90, 90, 90), width=2)
            for c in row["touches"]:
                if c["push"] < TOUCH_N:
                    continue
                col = colour.get(c["part"], (40, 90, 200))
                a = pt(c["at"])
                tip = (a[0] + PXN * float(c["force"] @ ax), a[1] - PXN * float(c["force"] @ ay))
                tail = (2 * a[0] - tip[0], 2 * a[1] - tip[1])            # drawn pushing into the thing: from outside to the touch
                dr.line([tail, a], fill=col, width=3)
                dr.ellipse([a[0] - 3, a[1] - 3, a[0] + 3, a[1] + 3], fill=col)
            dr.text((x0 + 8, oy + H * 0.36 if view == 0 else oy + H * 0.42), "seen end on (table below)" if view == 0 else "seen from above", fill=(110, 110, 110))
        m = told["moments"][name]
        line = "  ".join(f"{s} {m[s]['N']:.1f} N" for s in ("thumb", "fingers", "palm") if s in m)
        dr.text((x0 + 8, 2 * H + 8), line + (f"   turned {m['turned']['deg']:.0f} deg" if "turned" in m else ""), fill=(40, 40, 40))
    img.save(path)
    return path
