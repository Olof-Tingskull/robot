"""The one way out: what the rest of robot/ wants the motors to do goes through here. Today the motors are the
simulation's pretend ones (`world`: sim/physics); later real ones, and the callers do not change."""
import tomllib
from pathlib import Path

import numpy as np

HAND = Path(__file__).resolve().parent / "hand" / "flat" / "hand.toml"


def hand():
    """The hand's description here (hand.toml)."""
    return tomllib.loads(HAND.read_text())


def strength():
    """The motors' strength (hand.toml [motors])."""
    return hand()["motors"]


def over_old(load, scene):
    """Puts this hand over the old project's own (its config as loaded and its model as read: the files stay as they
    are): the motors' strength and the thumb's length. Both bridges to the old project call this before a hand is
    built. `load`, `scene`: the old project's config reader and its model builder."""
    h = hand()
    m, c = h["motors"], load("hand")
    c["servos"]["fingers_base_force_N"], c["servos"]["thumb_lift_torque_Nm"] = m["first_joints_pull_max_N"], m["thumb_root_torque_max_Nm"]
    c["thumb"]["length_scale"] = h["thumb"]["length_of_old"]
    if getattr(scene, "hand_as_here", False):
        return
    as_old = scene.hand_xml

    def hand_xml():
        """The old project's hand with the other three motors' limits as hand.toml has them."""
        import re
        m, s = strength(), as_old()
        for name, limit in (("fingers_tips", f'-{m["outer_joints_pull_max_N"]:g} 0'), ("thumb_flex", f'-{m["thumb_string_pull_max_N"]:g} 0'),
                            ("thumb_swing", f'-{m["thumb_swing_torque_max_Nm"]:g} {m["thumb_swing_torque_max_Nm"]:g}')):
            line = re.search(rf'<general name="{name}"[^>]*/>', s)
            assert line, f"the old hand's model has no motor called {name}"
            s = s.replace(line.group(0), re.sub(r'forcerange="[^"]*"', f'forcerange="{limit}"', line.group(0)))
        return s

    scene.hand_xml, scene.hand_as_here = hand_xml, True


def send(world, out):
    """Grip's answer to the hand: its fingers' motors, and where the wrist should be if grip is moving it."""
    # `stop_pull_N`: the fingers, told fully closed, stand against their stop with this much pull on their string
    # (None: the usual `stop_pull_N` of hand.toml); never more than the motor's most
    # `pull_N`: [the first joints' string, the outer joints'] pull this much harder than their place asks
    pull, more = out.get("stop_pull_N"), out.get("pull_N")
    if (pull is None and more is None) or not hasattr(world, "command"):
        world.hand.command(out["fingers"])
    else:
        m = strength()
        most = (m["first_joints_pull_max_N"], m["outer_joints_pull_max_N"])
        world.command(out["fingers"], None if pull is None else min(float(pull), most[0]),
                      None if more is None else [float(np.clip(x, 0.0, top)) for x, top in zip(more, most)])
    if out.get("hand_to") is not None:
        wrist(world, out["hand_to"][0], out["hand_to"][1])


def wrist(world, pos, quat):
    """Where the wrist should be by the next tick. The simulation moves it there smoothly through the tick (a real
    motor does not jump either: a wrist that jumped 2 mm a tick shook a held can out of the hand)."""
    world.wrist_goal = (np.asarray(pos, float), np.asarray(quat, float))
