"""The senses: everything the robot knows about the world and itself, in one place. Nothing else in robot/ may ask
the simulation anything.

Today they read the simulation directly (`world`: sim/physics). Later they read a camera and real sensors, and what
comes out keeps its shape. A sense can be made wrong on purpose here: `seen_off_m` moves where the thing is seen."""
import numpy as np


def read(world, dt, seen_off_m=(0.0, 0.0, 0.0)):
    """What the hand knows this tick:

    dt          the time since the last tick (s)
    feel        what the fingers, the thumb and the palm feel, how far the motors have closed, the joints' angles
    hand        where the wrist is (position, turn)
    hand_told   where the wrist was last told to be
    thing       where the thing is seen (position, turn): simulation data, off by `seen_off_m`
    on_table    whether the thing touches the table: simulation data (a real hand would feel the weight go)"""
    tp, tq = world.thing_pose()
    hp, hq = world.hand.pose()
    gp, gq = world.hand.target()
    return {"dt": float(dt), "feel": world.hand.feel(), "hand": [hp.tolist(), hq.tolist()],
            "hand_told": [gp.tolist(), gq.tolist()],
            "thing": [(tp + np.asarray(seen_off_m, float)).tolist(), tq.tolist()],
            "on_table": bool(world.contacts()["on_table"])}
