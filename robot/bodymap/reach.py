"""How far the fingers reach round a standing thing held against the palm: plain geometry from the hand's description
(robot/hardware/hand), no simulation asked. The first piece of the body's map that works from the description alone.

Seen from above, across the thing: the thing is a circle of its width, standing where the grip from the side puts it
(in the corner between the palm and the fingers, or as near the wrist as the thumb lets it). Each finger segment in
turn bends towards the palm until its inside face touches the circle, or to its joint's stop."""
import math, tomllib
from functools import lru_cache
from pathlib import Path

HAND = Path(__file__).resolve().parents[1] / "hardware" / "hand" / "flat" / "hand.toml"


@lru_cache(maxsize=1)
def hand():
    return tomllib.loads(HAND.read_text())


@lru_cache(maxsize=256)
def round_it(width_mm, gap_mm=2.0, snug_mm=3.0):
    """The fingers closed round a standing thing `width_mm` wide, `gap_mm` from the palm:

    round_deg   how far round the thing the fingertip ends, from the side that faces the palm: 90 the far side from the
                wrist, 180 the front (straight out from the palm), more than 180 on round the front to the thumb's side
    into_palm   how much of the last touching segment's press pushes the thing into the palm (1: straight in; 0 or
                less: none of it)
    touches     how many of the three segments touch it
    curl_N      how hard the outer joints' tendon must pull just to bend them this far against their own springs,
                before the segments press anything (a narrow thing takes a tight curl: more pull)"""
    h = hand()
    r, face = width_mm / 2.0, h["finger"]["face_mm"]
    # x out of the palm, z from the wrist towards the fingertips. The thing's middle, as the grip from the side places it:
    cx = h["palm"]["face_mm"] + r + gap_mm
    cz = max(h["palm"]["knuckles_mm"] - face - r + snug_mm, h["palm"]["thumb_clear_mm"] + r)
    jx, jz, heading = 0.0, h["palm"]["knuckles_mm"], 0.0   # a joint, and its segment's direction: 0 straight on, 90 out of the palm, 180 back towards the wrist
    touches, into_palm, bends = 0, 0.0, []
    for length, stop in zip(h["finger"]["segments_mm"], h["finger"]["stops_deg"]):
        bend = stop
        for k in range(int(stop * 10) + 1):              # bent a tenth of a degree at a time until its inside face touches
            a = math.radians(heading + k / 10.0)
            ux, uz = math.sin(a), math.cos(a)            # along the segment
            nx, nz = uz, -ux                             # out of its inside face (towards what it closes on)
            px, pz = cx - (jx + nx * face), cz - (jz + nz * face)
            along, off = px * ux + pz * uz, px * nx + pz * nz
            t = min(length, max(0.0, along))
            near = off if 0.0 <= along <= length else math.hypot(px - t * ux, pz - t * uz)
            if near <= r:
                bend, touches, into_palm = k / 10.0, touches + 1, -nx
                break
        a = math.radians(heading + bend)
        jx, jz, heading = jx + length * math.sin(a), jz + length * math.cos(a), heading + bend
        bends.append(bend)
    f = h["finger"]
    curl = max(k * math.radians(b) / (arm / 1000.0) for k, b, arm in zip(f["outer_springs_Nm_rad"], bends[1:], f["outer_arms_mm"]))
    # where the fingertip ends, round the thing's middle: from the side facing the palm, on round the far side
    at = math.degrees(math.atan2(jz - cz, cx - jx))      # 0 the palm's side, 90 the far side, ±180 the front
    return {"round_deg": round(at % 360.0, 1), "into_palm": round(into_palm, 2), "touches": touches,
            "curl_N": round(curl, 1)}
