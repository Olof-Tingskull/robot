"""Closings of grip's own: what the fingers and the thumb do, tick by tick, by what they feel. The old project's
closings (robot/bodymap/old.py: its claw, its pinch) are still used for everything else; one written here follows the
same form (`shape`, `step`, `release`, its state plain numbers), so grip.py runs it the same way.

FingersFirst: for a standing thing narrow enough for the fingers to go right round it (robot/grip/ways.py decides, from
its width). The old claw closes the fingers and lowers the thumb together; round a narrow thing the fingers then stop
on the thumb, which lies where they are heading, and the hand makes a ring wider than the thing (the salt shaker,
2026-11-21: the hand felt 1.7 N at the thumb and 0.5 N a finger, all of it its own fingers; on the thing 0.1 N). So:

    fingers   the first joints close until the fingers press as hard as asked, or to their stop
              (told fully closed and not pressing so yet, they are held there harder, as hard as the thumb will
              press them: `stop_pull_N` in grip's answer)
    wrap      the outer joints close round the thing until their tendon pulls as hard as asked
    thumb     only now the thumb comes down, onto the fingers or the thing, and holds its touch

It lets go the other way round: the thumb lifts off first, then the fingers open.

LeanIn: the old pinch from above, for a small light standing thing held against the thumb's upright flat
(robot/bodymap/pinch.py). Its thumb squeezes by leaning in at its root. A thing of a few grams never presses back as
hard as the hand's touch threshold, so the old pinch never said "holds it" and waited out its time; this one says so
once the thumb has leant in as far as it may and stayed there.
For a heavier thing (the firm pinch) it is also told the shape the thumb settles into when it presses (its middle joint
straight, its last joint bent `flat_q3`, at the lift `settle_lift`: docs/lessons.md) and keeps the thumb's last segment
at that tilt while it squeezes, by its string, from what its own joints say: leaning in by the root alone pushes the
last joint open and the flat tips back off the thing; pulling the string by a fixed share curls the last joint under
the thing and scoops it up."""
import math, tomllib
from functools import lru_cache
from pathlib import Path

import numpy as np

from robot.bodymap import old


@lru_cache(maxsize=1)
def _numbers():
    return tomllib.loads((Path(__file__).resolve().parent / "grip.toml").read_text())


class Claw(old.Claw):
    """The old claw (fingers and thumb close together, each to its own press), with one thing put right: fingers that
    have felt the thing and then feel nothing go on closing. (The old one never did: a thumb pushing a grapefruit
    into the palm brushed it past the fingers' first segments, they felt it for a moment, and from then on they
    stood where they were, 27 degrees closed, pressing nothing: the thing was held between thumb and palm and
    fell out at the lift. Seen once the simulated stops were firm, 2026-12-02; before, the soft joints happened to
    keep a touch.)"""
    def step(self, feel, dt):
        cmd, settled = super().step(feel, dt)
        if not self.wrap or self.phase == "closing" or getattr(self, "gave_up", False):
            return cmd, settled
        touch = feel.parts()
        if self.c["feel_tips"] and feel.tips is not None:
            touch[:4] = np.maximum(touch[:4], feel.tips[:4])
        if any(touch[i] >= self.thr for i in range(4)) or self.close[self.ft] >= 1.0:
            return cmd, settled
        self.close[self.ft] = min(1.0, self.close[self.ft] + self.c["approach_close_per_s"] * dt)
        self.calm_s, self.settled = 0.0, False
        return self._cmd(), False


class FingersFirst(old.Claw):
    def shape(self):
        cmd = super().shape()
        self.stage, self.thumb_up = "fingers", False
        self.stop_pull_N = None
        return cmd

    def step(self, feel, dt):
        c, thr = self.c, self.thr
        touch = feel.parts()
        rate = c["approach_close_per_s"] * dt
        ok = False
        if self.stage == "fingers":
            if float(sum(touch[:4])) >= float(sum(self.targets[:4])) or (self.close[0] >= 1.0 and self._firm(dt)):
                self.stage = "wrap"
            else:
                self.close[0] = min(1.0, self.close[0] + rate)
        elif self.stage == "wrap":
            if feel.each()[1] >= self.wrap_N or self.close[1] >= 1.0:
                self.stage, self.phase = "thumb", "wrapped"
            else:
                self.close[1] = min(1.0, self.close[1] + rate)
        else:                                            # the thumb, as the claw's: lowered until it presses, then holding its touch
            self.close[2] = min(self.bend, self.close[2] + rate)
            if self.thumb_phase == "lower":
                if touch[4] >= thr:
                    self.thumb_phase, self.contact_lift = "hold", self.lift
                elif self.lift <= self.min:
                    self.thumb_phase = "free"
                else:
                    self.lift = max(self.min, self.lift - math.radians(c["lower_deg_s"]) * dt)
            if self.thumb_phase == "hold":
                err = self.targets[4] - touch[4]
                lo = max(self.min, self.contact_lift - math.radians(c["press_max_deg"]))
                self.lift = float(np.clip(self.lift - math.radians(c["lift_gain_deg_per_Ns"]) * err * dt, lo, self.start))
                ok = abs(err) <= c["touch_band_N"] or self.lift <= lo
            elif self.thumb_phase == "free":
                ok = True
        self.calm_s = self.calm_s + dt if ok else 0.0
        self.settled = self.calm_s >= c["settle_s"]
        return self._cmd(), self.settled

    def _firm(self, dt):
        """Fingers told fully closed are held there harder, step by step, up to `pull_most_N` (what holds them against
        the thumb's press at their tips); True when there. (Told fully closed their string pulls about 40 N whatever
        the motor can do: fingers folded to their stop then held 3 N against a box, and a thumb pressing 8 N pushed
        the box through them. What the fingers' insides feel is no guide here: a box's corner under the last segment
        pressed 6 N and they felt 0.2.)"""
        if not getattr(self, "pull_most_N", None):
            return True
        self.stop_pull_N = min(self.pull_most_N, (self.stop_pull_N or self.pull_from_N) + self.pull_N_per_s * dt)
        return self.stop_pull_N >= self.pull_most_N

    def release(self, feel, dt):
        """Letting go: the thumb lifts off the fingers first; when it is up, the fingers open."""
        if not self.thumb_up:
            if not self.letting_go and feel.servos is not None:
                self.lift = max(self.lift, float(feel.servos[2]))   # from where the thumb is, not from where it was told (the claw's `_open` says why)
            self.letting_go = True
            self.lift = min(self.start, self.lift + math.radians(2 * self.c["lower_deg_s"]) * dt)
            self.close[2] = max(self.bend_in, self.close[2] - self.c["approach_close_per_s"] * dt)
            self.thumb_up = self.lift >= self.start - 1e-9
            return self._cmd(), False
        return self._open(feel, dt)


class _WithTip:
    """What the hand feels, the thumb's press being the larger of what its inside faces and its tip's end feel: in the
    level pinch the thumb often presses with the round end of its tip, which its inside faces do not feel."""
    def __init__(self, feel):
        self._feel = feel

    def __getattr__(self, name):
        return getattr(self._feel, name)

    def parts(self):
        p = np.array(self._feel.parts(), float)
        if self._feel.tips is not None:
            p[4] = max(p[4], float(self._feel.tips[4]))
        return p


class _Land:
    """Landing on the table by feel, for a hand that hears late and feels with noise (grip.toml [land]). As the old
    pinch's: down until an end feels the table, then back up a hair. But slower, at a firmer touch, and before the
    hair the hand goes up until no end feels the table any more: how far that is, the touch says, not a number (heard
    30 ms late the hand has gone 0.9 mm further down by the time it stops)."""
    def _land(self, feel, dt):
        n = _numbers()["land"]
        self.p = {**self.p, "land_m_s": n["m_s"], "land_touch_N": n["touch_N"]}
        if not getattr(self, "freeing", False):
            was = self.back_left
            cmd = super()._land(feel, dt)
            if was <= 0.0 and self.back_left > 0.0 and not self.landed and n["free_max_mm"] > 0.0:
                self.freeing, self.freed_m, self.back_after, self.back_left = True, 0.0, self.back_left, 0.0   # an end has just touched
            return cmd
        ends = feel.tips if feel.tips is not None else feel.parts()[:5]
        cmd = old.Command(close=(self.fingers_now, self.tips, self.bend), spread=self.spread, swing=self.swing, lift=self.lift)
        if float(np.max(ends[:5])) < n["free_N"] or self.freed_m >= n["free_max_mm"] / 1000.0:
            self.freeing, self.back_left = False, self.back_after
            return cmd
        go = self.p["land_m_s"] * dt
        self.freed_m += go
        self.land_left += go
        cmd.move = -self.down * self.p["land_m_s"]
        return cmd


class _Ride:
    def _ride(self, feel, dt, also=False):
        """The hand's lowest point changes as its fingers or its thumb swing (curled fingertips reach up to 5 mm
        lower in mid-swing than when they press; a thumb leaning in reaches lower as it comes). The hand rides up
        and down by as much, so that its lowest point stays where it was when it had landed and gone back up: worked
        out from its own joint angles on the hand's map (`ride`; without it curled fingertips scraped the table on
        their way in and took it for the thing). The hand's move, or None."""
        if not (getattr(self, "ride", False) or also) or feel.joints is None:
            return None
        reach = max(float(x) for x in old.lowest(old.hand_map().joints(feel.joints), self.down)[:2])
        if getattr(self, "reach_landed", None) is None:
            self.reach_landed, self.rode = reach, 0.0
        step = float(np.clip((self.reach_landed - reach) - self.rode, -self.p["wrist_m_s"] * dt, self.p["wrist_m_s"] * dt))
        self.rode += step
        return self.down * step / dt


class LeanIn(_Ride, _Land, old.Pinch):
    def reset(self):
        super().reset()
        self.leant_s, self.string = 0.0, 0.0

    def shape(self):
        cmd = super().shape()
        self.walled, self.wall_far, self.letting = not getattr(self, "wall_first", False), 1.0, False
        return cmd

    def _cmd(self, dt=0.0):
        """What the hand is told. The wrist's own move: with the wall first (`wall_first`), none while the thumb closes
        and holds (the wall is at the thing already); letting go, the wall draws back all the way it came, in step
        with the thumb opening. Else as the old pinch: in step with the thumb's bend."""
        if not getattr(self, "wall_first", False):
            cmd = super()._cmd(dt)
        else:
            cmd = old.Command(close=(self.fingers_now, self.tips, self.bend), spread=self.spread, swing=self.swing, lift=self.lift)
            if dt > 0.0 and self.open_m > 0.0 and self.letting:
                want = self.wall_far * float(np.clip((self.bend - self.bend_open) / (self.bend_meet - self.bend_open), 0.0, 1.0))
                step = float(np.clip(want - self.moved, -self.p["wrist_m_s"] * dt / self.open_m, 0.0))
                self.moved += step
                cmd.move = -self.axis * self.open_m * step / dt
        if getattr(self, "flat_gain", 0.0):
            cmd.close = (cmd.close[0], cmd.close[1], cmd.close[2] + self.string)
        return cmd

    def _to_the_thing(self, feel, dt):
        """The wall first: the hand slides towards the thumb's side until a fingertip feels the thing, or it has gone
        as far as the thing can be (how far open it came in, and how far off the thing may stand). The thumb stays
        open. A thing too light to be felt sliding (a dice: 0.025 N) is pushed along by the flat wall, up to that far;
        either way it is against the wall when the thumb comes. (Closing both at once, a thing 5 mm nearer the thumb
        than believed was met by the thumb's tip early, high and from above, and pushed 10 mm before a finger was
        behind it.) Answers the command while on the way, None when there."""
        touch = feel.parts()
        wall = float(np.maximum(touch[:4], feel.tips[:4]).sum()) if feel.tips is not None else float(touch[:4].sum())
        if wall >= self.thr or self.moved * self.open_m >= self.wall_m:
            self.walled, self.wall_far = True, self.moved
            return None
        self.moved += self.p["wrist_m_s"] * dt / self.open_m
        cmd = self._cmd()
        cmd.move = -self.axis * self.p["wrist_m_s"]
        return cmd

    def _land(self, feel, dt):
        """Landing, with a check of what was landed on where the hand comes in tight (`probe_m`, how far it then steps:
        set where it is less open on each side than a thing may stand off). An end that touches `probe_early_m`
        before the table should come may be on the thing: the hand lifts `probe_up_m`, steps `probe_m` away from that
        end's side (the thumb's: towards the thumb, so that the wall of fingers comes nearer the thing; a fingertip's:
        the other way), and comes down again. So may a side that touches while the other side reaches `probe_lowest_m`
        lower: the table would have met that one first. `probe_lower_m` lower: the first touch was the thing, it stays there.
        Not lower: it was the table, and it steps back as it goes up."""
        step_m = getattr(self, "probe_m", 0.0)
        if step_m <= 0.0 or self.landed:
            return super()._land(feel, dt)
        v, ph = self.p["land_m_s"], getattr(self, "probe", "")
        cmd = old.Command(close=(self.fingers_now, self.tips, self.bend), spread=self.spread, swing=self.swing, lift=self.lift)
        full = self.land_m + self.rise_m + self.p["land_extra_m"]
        if ph == "":
            cmd = super()._land(feel, dt)
            if self.back_left > 0.0 and not self.landed:                # an end has just touched
                came = full - self.land_left
                ends = feel.tips if feel.tips is not None else feel.parts()[:5]
                thumbs = bool(self.thumb_landed)         # (which end met it: by now the hand has let go of it again)
                # … or the side that touched is not the hand's lowest: the table would have met the other side first
                # (by the hand's own shape: the open thumb's end hangs 4 to 5 mm lower than the fingertips')
                higher = False
                if feel.joints is not None and getattr(self, "probe_lowest_m", 0.0):
                    thumb, fingers = (float(x) for x in old.lowest(old.hand_map().joints(feel.joints), self.down)[:2])
                    higher = ((fingers - thumb) if thumbs else (thumb - fingers)) > self.probe_lowest_m
                if came < self.land_m + self.rise_m - self.probe_early_m or higher:
                    self.probe, self.probe_came, self.back_left = "up", came, 0.0
                    self.probe_side = -1.0 if thumbs else 1.0
                    self.probe_left = self.probe_up_m
                else:
                    self.probe = "done"
            return cmd
        if ph == "done":
            return super()._land(feel, dt)
        if ph == "up":
            cmd.move = -self.down * v
            self.land_left += v * dt
        elif ph in ("side", "back"):
            cmd.move = (self.probe_side if ph == "side" else -self.probe_side) * self.axis * v
        elif ph == "down":
            ends = feel.tips if feel.tips is not None else feel.parts()[:5]
            if float(np.max(ends[:5])) >= self.p["land_touch_N"] or self.land_left <= 0.0:
                lower = (full - self.land_left) - self.probe_came >= self.probe_lower_m
                self.probe, self.probe_left = ("done", 0.0) if lower else ("back", step_m)
                return cmd if not lower else super()._land(feel, dt)
            cmd.move = self.down * v
            self.land_left -= v * dt
            return cmd
        self.probe_left -= v * dt
        if self.probe_left <= 0.0:
            self.probe, self.probe_left = {"up": ("side", step_m), "side": ("down", 0.0), "back": ("done", 0.0)}[ph]
        return cmd

    def _keep_flat(self, feel, dt):
        """The firm pinch: once the thumb is on the thing and its middle joint has straightened, its string is pulled
        in or let out until its last segment is at the planned tilt: the planned bend of its last joint, less what
        the root has leant in past where it was to settle."""
        if not getattr(self, "flat_gain", 0.0) or feel.joints is None:
            return
        q2, q3 = float(feel.joints[self.i2]), float(feel.joints[self.i3])
        if self.thumb_on and self.state == "holding" and q2 <= self.settled_q2:
            # (only once the middle joint is straight: until then the thumb is soft, and its string would press
            # with a thumb that still gives way)
            want = self.flat_q3 - self.tilt_per_lean * (self.settle_lift - float(feel.joints[self.il]))
            self.string = float(np.clip(self.string + self.flat_gain * (want - q3) * dt, 0.0, self.string_max))
        elif not self.thumb_on:
            self.string = max(0.0, self.string - self.flat_gain * dt)

    def step(self, feel, dt):
        if getattr(self, "tip_feels", False):
            feel = _WithTip(feel)
        if not self.landed:
            cmd = self._land(feel, dt)
            if cmd is not None and not self.landed:
                return cmd, False
        if not self.walled:
            cmd = self._to_the_thing(feel, dt)
            if cmd is not None:
                return cmd, False
        self._keep_flat(feel, dt)
        if getattr(self, "stop_pull_per_N", None):       # the wall of fingers is held as hard as the thumb presses it now
            self.stop_pull_N = float(np.clip(self.stop_pull_per_N * float(feel.parts()[4]), self.stop_pull_least_N, self.stop_pull_most_N))
        cmd, settled = super().step(feel, dt)
        leant = self.state == "closing" and self.landed and self.lift <= self.lift_min + 1e-9
        self.leant_s = self.leant_s + dt if leant else 0.0
        if self.leant_s >= self.c["settle_s"]:
            self.settled = settled = True
        return self._riding(cmd, feel, dt, True), settled

    def _thumb_level(self, feel, dt):
        """The thumb leans in by swinging about its root, so its end rises as it comes (8 mm from open to a thin thing).
        Pressed to a thing meanwhile, it drags that side upwards: a 230 g phone on its edge hung on the thumb alone, at
        all its skin could hold, and swung 16 to 28 degrees. The hand sinks by as much as the thumb's end has risen
        since the landing, worked out from its own joint angles on the hand's map; no further than keeps its lowest
        point where it landed, plus the room the plan left under the fingertips (`sink_room_m`). (Near the table this
        is what brings the fingertips' ends down to it: the open thumb's end hangs 5 mm lower and lands first; left
        5 mm up, a macaron pushed to them slid in under.) The hand's move, or None."""
        if feel.joints is None:
            return None
        low = old.lowest(old.hand_map().joints(feel.joints), self.down)
        thumb, lowest = float(low[0]), max(float(x) for x in low[:2])
        if getattr(self, "low_landed", None) is None:
            self.thumb_reach_landed, self.low_landed, self.sunk = thumb, lowest, 0.0
        want = min(self.thumb_reach_landed - thumb, (self.low_landed - lowest) + getattr(self, "sink_room_m", 0.0))
        step = float(np.clip(want - self.sunk, -self.p["wrist_m_s"] * dt, self.p["wrist_m_s"] * dt))
        self.sunk += step
        return self.down * step / dt

    def _riding(self, cmd, feel, dt, taking=False):
        """The command with the hand's own move in height added: its ride on its lowest point (`_ride`, if `ride`), or,
        while it takes a thing, the thumb's end kept level (`ride_take`, `_thumb_level`)."""
        ride = self._thumb_level(feel, dt) if taking and getattr(self, "ride_take", False) else self._ride(feel, dt)
        if ride is not None:
            move = getattr(cmd, "move", None)
            cmd.move = ride if move is None else np.asarray(move, float) + ride
        return cmd

    def release(self, feel, dt):
        """Letting go. Evenly, if asked (`let_go` "even": a thing that can roll): the thumb backs off slowly for as long
        as it still feels the thing, its string with it, and the wall of fingers draws back at the same pace; only
        then the hand opens at its usual speed. A thing that stands is let go at once: slowly, the thumb pushes a
        light one 7 to 9 mm after the wall. (Opened at once, the wall sprang back as the thumb left and flicked a round thing away at 4 to 15 cm a
        second. Letting the press off first and drawing the wall back afterwards was tried twice and is worse: the
        wall's spring pushed a cucumber over the thumb's tip, 13 cm a second.)"""
        feel = _WithTip(feel) if getattr(self, "tip_feels", False) else feel
        self.letting = True
        slow = self.even and not self.free
        k = self.p["let_go_m_s"] / (4 * self.p["close_m_s"]) if slow else 1.0
        self.string = max(0.0, getattr(self, "string", 0.0) - 4 * self.rate * k * dt)
        cmd, done = super().release(feel, dt)
        return self._riding(self._leave_level(cmd, feel, dt, slow), feel, dt), done

    def _leave_level(self, cmd, feel, dt, slow):
        """The thumb opens by swinging about its root, high above the thing: its end comes lower as it goes (7 mm for
        a full opening). Sunk into a thing's side it then drags that side down as it leaves, and a light thing is
        tipped over (a dice with the skin that sinks 2 mm: 8 of 14 tries; so: 14). The hand rises by as much as the
        thumb's end reaches lower than when it began to open, worked out from its own joint angles on the hand's map.
        Not while it backs off slowly (a thing that can roll: the wall draws back with it), nor where the hand rides
        on its lowest point already (`ride`)."""
        if slow or getattr(self, "ride", False) or feel.joints is None:
            return cmd
        reach = float(old.lowest(old.hand_map().joints(feel.joints), self.down)[0])
        if getattr(self, "thumb_reach", None) is None:
            self.thumb_reach, self.rose = reach, 0.0
        step = float(np.clip(max(0.0, reach - self.thumb_reach) - self.rose, 0.0, self.p["wrist_m_s"] * dt))
        self.rose += step
        move, up = getattr(cmd, "move", None), -self.down * step / dt
        cmd.move = up if move is None else np.asarray(move, float) + up
        return cmd


class Span(_Ride, _Land, old.Pinch):
    """A wide thing taken from above: the thumb stands straight down on one side as a post, the fingers, opened wide,
    short of their stop and curled so that their last segments stand upright, on the other. The old pinch does the
    coming down and the landing on the table by feel. Then, differently:

        the post comes to the thing   the thumb stays straight, its outer joints at their stops (bent a little, as the
                              old pinch closes it, it straightens when pushed: the fingers pushed a block of butter
                              18 mm across the table into it). The whole hand slides until the thumb feels the thing
        the fingers come      their first joints close until the fingertips feel the thing, the hand rising by as much
                              as they swing lower (the hand's map)
        the fingers squeeze   from there their string pulls harder, step by step, until the thumb feels the press asked
                              for (short of their stop the fingers hold by pull alone: told a place they press 1.2 N
                              together at the most, whatever the motor can do, and a 200 g can slid out)
        the curl is kept      the press at the fingertips straightens the outer joints; their string pulls harder by
                              as much as the joints say they have opened from the planned curl
        the thumb is a post   its root's motor holds a place and gives 1.9 degrees for each newton at its tip; so it is
                              told further in by that much for each newton the fingers are told to press, at the same
                              moment, and by what its own joint says it has still been pushed back from where it met
                              the thing

    A thumb that has slid as far as it may without feeling the thing stays there, and the fingers bring the thing to
    it."""
    def reset(self):
        super().reset()
        self.pull_N, self.post, self.slid, self.risen, self.mid_air, self.reach_landed = None, None, 0.0, 0.0, None, None

    def _told(self, move=None):
        cmd = old.Command(close=(self.fingers_now, self.tips, self.bend + getattr(self, "bend_more", 0.0)), spread=self.spread, swing=self.swing, lift=self.lift)
        if move is not None:
            cmd.move = move
        return cmd

    def step(self, feel, dt):
        feel = _WithTip(feel)
        c, p, thr = self.c, self.p, self.thr
        if not self.landed:
            cmd = self._land(feel, dt)
            if cmd is not None and not self.landed:
                return cmd, False
        touch = feel.parts()
        wall = float(np.maximum(touch[:4], feel.tips[:4]).sum()) if feel.tips is not None else float(touch[:4].sum())
        self.wall_on = wall >= thr
        ok, move = True, None
        if not self.thumb_on:                             # the post comes to the thing
            ok = False
            if touch[4] - self.table_N >= thr or self.slid >= self.slide_max_m:
                self.thumb_on = True
            else:
                self.slid += self.slide_m_s * dt
                move = self.axis * self.slide_m_s
        if self.thumb_on:
            err = self.target - (touch[4] - self.table_N)
            if getattr(self, "both", False):              # the press is the lesser of the two sides': on the table the thumb also
                err = self.target - min(touch[4] - self.table_N, wall)    # feels what it takes to push the thing along it
            pull = list(self.pull_N or (0.0, 0.0))
            if not self.wall_on and pull[0] <= 0.0 and self.fingers_now < self.fingers_most:    # the fingers come to the thing
                step = min(getattr(self, "fingers_per_s", p["fingers_pull_per_s"]) * dt, self.fingers_most - self.fingers_now)
                self.fingers_now += step
                if self.fingers_now <= self.fingers_meet:
                    move = -self.down * self.rise_per_closing * step / dt
                ok = False
            elif err > 0.0 and self._behind():            # (a bent thumb is still giving way and the hand has not caught up: wait)
                ok = False
            else:                                         # … and squeeze it against the post
                more = float(np.clip(self.pull_gain_N_per_Ns * err, -self.pull_max_N_per_s, self.pull_max_N_per_s))   # (no faster than its motor winds)
                pull[0] = float(np.clip(pull[0] + more * dt, 0.0, self.pull_most_N[0]))
            if feel.joints is not None and getattr(self, "string_m_per_rad", None):
                # hooked fingertips (a low thing): the thing's weight drags their outer joints open, and their string,
                # told a place, is a soft spring (a table knife lifted 34 mm sagged in the fingertips and rolled out).
                # The string pulls harder by how much of it the joints say has been drawn out, at once and for as
                # long as it stays out: it is held as if several times stiffer
                out = self.string_m - float(sum(w * feel.joints[i] for w, i in zip(self.string_m_per_rad, self.i_curl)))
                self.string_out_ms = float(np.clip(getattr(self, "string_out_ms", 0.0) + out * dt, 0.0, self.pull_most_N[1] / self.string_N_per_m_s))
                pull[1] = float(np.clip(self.string_N_per_m * out + self.string_N_per_m_s * self.string_out_ms, 0.0, self.pull_most_N[1]))
                # … and the thumb's string the same, from the moment both sides press as hard as asked: it is held as
                # it stands then (its hooked last joint was dragged open 12 degrees as the lift began. Held to the
                # plan's amount from the start, the string wound itself in against the thing and the thumb's tip
                # climbed a marker)
                taken = float(sum(w * feel.joints[i] for w, i in zip(self.thumb_m_per_rad, self.i_thumb)))
                if getattr(self, "thumb_string_m", None) is None:
                    if ok and abs(err) <= c["touch_band_N"]:
                        self.thumb_string_m, self.thumb_out_ms, self.bend_more = taken, 0.0, 0.0
                else:
                    out = self.thumb_string_m - taken
                    self.thumb_out_ms = float(np.clip(self.thumb_out_ms + out * dt, 0.0, self.bend_more_max / self.thumb_bend_per_m_s))
                    self.bend_more = float(np.clip(self.thumb_bend_per_m * out + self.thumb_bend_per_m_s * self.thumb_out_ms, 0.0, self.bend_more_max))
            elif feel.joints is not None:
                curl = float(np.mean([feel.joints[i] for i in self.i_curl]))
                pull[1] = float(np.clip(pull[1] + self.curl_gain_N_per_rad_s * (self.curl - curl) * dt, 0.0, self.pull_most_N[1]))
                # the post stays where it met the thing: its root is told further in by what the fingers are being
                # told to press (its motor gives 1.9 degrees a newton: 3 mm at its tip, and the thing was shoved that
                # far across the table as the squeeze built), and by what its own joint says is still missing
                at = float(feel.joints[self.il])
                if self.post is None:
                    self.post, self.lift_met, self.post_more = at, self.lift, 0.0
                self.post_more += self.post_gain_per_s * (self.post - at) * dt
                lean = self.post_share * pull[0] * self.press_per_pull * self.post_rad_per_N
                self.lift = float(np.clip(self.lift_met + self.post_more - lean, self.lift_open - self.post_max, self.lift_open))
            self.pull_N = pull
            spent = pull[0] >= self.pull_most_N[0] - 1e-6
            if abs(err) > c["touch_band_N"] and not (err > 0.0 and spent):
                ok = False
            if not (touch[4] >= thr and self.wall_on):
                ok = False
        follow = self._follow(feel, dt)
        if follow is not None and self.thumb_on:
            move = follow if move is None else move + follow
        ride = self._ride(feel, dt)
        if ride is not None:
            move = ride if move is None else move + ride
        self.state = "holding" if self.thumb_on else "closing"
        self.calm_s = self.calm_s + dt if ok else 0.0
        self.settled = self.calm_s >= c["settle_s"]
        return self._told(move), self.settled

    def _behind(self):
        """A bent thumb is giving way and the hand has not yet followed it by `behind_m`: the squeeze waits (squeezed
        on at once, a table knife was shoved 8 mm into the soft thumb and then pushed back)."""
        if not getattr(self, "settle_m_per_rad", 0.0) or getattr(self, "mid_air", None) is None:
            return False
        return self.want_m - self.followed > self.behind_m

    def _follow(self, feel, dt):
        """A bent thumb (a low thing lying down): pressed, its middle joint straightens and its point goes back in the
        hand, by up to 8 mm, softly (0.2 to 0.45 N), before it is stiff. The hand follows by as much, so that the
        point stays where it is on the table: by what that joint says it has straightened since it came in, times the
        hand's map's share (`settle_m_per_rad`). The hand's move (or None: a straight thumb)."""
        if not getattr(self, "settle_m_per_rad", 0.0) or feel.joints is None:
            return None
        mid = float(feel.joints[self.i_mid])
        if getattr(self, "mid_air", None) is None:
            self.mid_air, self.followed, self.want_m = mid, 0.0, 0.0
        want = self.want_m = self.settle_m_per_rad * max(0.0, self.mid_air - mid)
        step = float(np.clip(want - self.followed, -self.p["wrist_m_s"] * dt, self.p["wrist_m_s"] * dt))
        self.followed += step
        return self.axis * step / dt

    even = True                                           # this closing lets go evenly: grip keeps the hand still until it is `free`

    def release(self, feel, dt):
        """Letting go, the taking backwards. The hand still: the fingers' strings let their pull off over `let_go_s`,
        and the thumb's root, told further in by what the fingers pressed, is told back by the same at the same
        moment: neither side is left pressing alone. (The fingers let go in a sixth of a second while the thumb was
        still told to press: it shoved a can on its side away at 9 cm a second.) Then the thumb leans back a little
        until it feels nothing; then the fingers open, and the thumb stands where it is, a post still: grip moves
        the hand off the thing."""
        if not self.free:
            if self.pull_N and max(self.pull_N) > 0.0:
                if getattr(self, "pull_let_go", None) is None:
                    self.pull_let_go = list(self.pull_N)
                left = [max(0.0, x - x0 * dt / self.let_go_s) for x, x0 in zip(self.pull_N, self.pull_let_go)]
                share = left[0] / self.pull_let_go[0] if self.pull_let_go[0] > 0.0 else 0.0
                self.pull_N = left
                if self.post is not None:
                    lean = self.post_share * left[0] * self.press_per_pull * self.post_rad_per_N
                    self.lift = float(np.clip(self.lift_met + share * self.post_more - lean, self.lift_open - self.post_max, self.lift_open))
                follow, ride = self._follow(feel, dt), self._ride(feel, dt)
                return self._told(ride if follow is None else follow if ride is None else follow + ride), False
            if self.pull_N is not None:
                self.pull_N, self.pull_let_go, self.ease_s = None, None, 0.0
                if self.post is not None:
                    self.lift = self.lift_met
            # … then the thumb leans back a little, slowly, until it feels nothing, the fingers still where they
            # are: what press is left in it (it met the thing at the least it can feel, 0.3 N) would push a round
            # thing after the fingers as they open
            self.ease_s += dt
            feel = _WithTip(feel)
            if float(feel.parts()[4]) - self.table_N < self.c["let_go_free_N"] or self.ease_s >= self.back_off_s:
                self.free = True
            else:
                self.lift = min(self.lift + self.back_off_max / self.back_off_s * dt, math.radians(90.0))
                return self._told(), False
        self.fingers_now = max(self.fingers, self.fingers_now - 4 * self.p["fingers_pull_per_s"] * dt)
        return self._told(), False
