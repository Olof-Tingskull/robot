"""The old grip project's calculation of where to put the hand and how to shape it, used as it is until it is rebuilt
here. It works the hand's reach out by asking the physics engine for distances (the first of the three ways the old
grip code and the simulation are mixed): here it must come to work from `robot/hardware`'s description alone.

Also the old project's plain geometry helpers (no simulation in them)."""
import os, sys, tomllib
from pathlib import Path

OLD = tomllib.loads((Path(__file__).resolve().parents[2] / "old.toml").read_text())["handsim"]
os.environ["HANDSIM_VARIANT"] = OLD["variant"]
if OLD["folder"] not in sys.path:
    sys.path.insert(0, OLD["folder"])

from handsim.config import load                                                  # noqa: E402,F401
from robot.hardware import motors as _motors                                     # noqa: E402
from handsim import scene as _scene                                              # noqa: E402
_motors.over_old(load, _scene)                        # the hand as robot/hardware says it (motors, thumb), before a hand is built
from handsim.geometry import mat_from_quat, min_jerk, quat_conj, quat_mul, slerp   # noqa: E402,F401
from handsim.grips import GRIPS                                                  # noqa: E402,F401
from handsim.grips.claw import Claw, Wrap                                        # noqa: E402,F401
from handsim.grips.pinch import Pinch                                            # noqa: E402,F401
from handsim.hand import JOINTS, Command                                         # noqa: E402,F401
# for the pinch with the thumb's last segment upright (robot/bodymap/pinch.py): the old hand map (the hand's parts
# placed by its joint angles, asked of the physics engine) and the old calculation's check of a way in
from handsim.geometry import quat_from_mat                                       # noqa: E402,F401
from handsim.grips.claw import need_N                                            # noqa: E402,F401
from handsim.handmap import hand_map, inside_normals, link_dirs, lowest, pinch_map, pinch_opening         # noqa: E402,F401
from handsim.objects import rest_z                                               # noqa: E402,F401
from handsim.poser import BACK_NOISE, Poser, pinch_clear, thumb_back             # noqa: E402,F401
