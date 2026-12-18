"""A film of one run (off-screen, ffmpeg): a frame every 1/fps of simulated time, the order being carried out written
in the corner."""
import math, subprocess, tomllib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent


def picture(world, at, azimuth, elevation, distance, w, h, light_max=None, flat=True):
    """A picture of the scene for looking closely at what the hand does (sim/look.py).

    `flat`: drawn without perspective (the owner, 2026-11-21: "remove the perspective so things don't get smaller"):
    everything keeps its size whatever its distance, so from straight above a tall thing covers only its own
    footprint and the fingers round it are not hidden behind its top.

    The lights are turned down for a camera that looks steeply down. The scene has a lamp straight above the table
    and a lamp at the camera: looking down, both shine straight back off the table and it comes out plain white (the
    owner, 2026-11-21: "when looking from above everything is white"). The two lamps are dimmed, for this picture
    only, until what a level surface sends back is at most `light_max` ([film] in sim/run.toml).

    Only how the picture looks: nothing of the physics is touched."""
    import mujoco
    m = world.m
    if light_max is None:
        light_max = tomllib.loads((HERE / "run.toml").read_text())["film"]["light_max"]
    ambient = float(m.vis.headlight.ambient[0])
    head, lamps = m.vis.headlight.diffuse.copy(), m.light_diffuse.copy()
    lit = float(head[0]) * abs(math.sin(math.radians(elevation))) + float(lamps[:, 0].sum())
    k = min(1.0, max(0.0, light_max - ambient) / lit) if lit > 0 else 1.0
    m.vis.headlight.diffuse[:], m.light_diffuse[:] = head * k, lamps * k
    view = (int(m.vis.global_.orthographic), float(m.vis.global_.fovy))
    try:
        r = getattr(world, "_look", None)
        if r is None or (r.width, r.height) != (w, h):
            r = world._look = mujoco.Renderer(m, h, w)
        cam = mujoco.MjvCamera()
        cam.lookat[:] = at
        cam.azimuth, cam.elevation, cam.distance = azimuth, elevation, distance
        if flat:                                         # the engine's free camera is flat when the model says so; the picture
            m.vis.global_.orthographic = 1               # is then as high as `fovy` metres: as much as the perspective camera
            m.vis.global_.fovy = 2.0 * distance * math.tan(math.radians(view[1]) / 2.0)   # saw at the place it looked at
            cam.orthographic = 1
        r.update_scene(world.d, cam)
        return r.render().copy()
    finally:
        m.vis.headlight.diffuse[:], m.light_diffuse[:] = head, lamps
        m.vis.global_.orthographic, m.vis.global_.fovy = view


class Film:
    def __init__(self, path, thing, place):
        c = tomllib.loads((HERE / "run.toml").read_text())
        self.fps, (self.w, self.h) = c["film"]["fps"], c["film"]["size"]
        self.place = c["places"][place]
        self.big = max(thing["size_mm"]) / 1000.0
        self.cam, self.next_t = None, 0.0
        self.ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                                    f"{self.w}x{self.h}", "-r", str(self.fps), "-i", "-", "-c:v", "libx264", "-pix_fmt",
                                    "yuv420p", "-crf", "28", "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)

    def frame(self, world, label):
        if self.cam is None:                             # the camera: beside the way in, looking at the thing and its place
            tp, _ = world.thing_pose()
            hp, _ = world.hand.pose()
            way = tp - hp
            a = math.degrees(math.atan2(way[1], way[0])) if np.linalg.norm(way[:2]) > 0.3 * np.linalg.norm(way) else 0.0
            at = tp + np.array([self.place[0] / 2, self.place[1] / 2, 0.05])
            self.cam, self.next_t = (at, a + 90 + 25, -28, 0.42 + 0.6 * self.big), world.t
        if world.t + 1e-9 < self.next_t:
            return
        self.next_t += 1.0 / self.fps
        img = Image.fromarray(world.picture(*self.cam, self.w, self.h))
        d = ImageDraw.Draw(img)
        d.rectangle([6, 6, 12 + 7 * len(label), 22], fill=(255, 255, 255))
        d.text((10, 8), label, fill=(0, 0, 0))
        self.ff.stdin.write(img.tobytes())

    def close(self):
        self.ff.stdin.close()
        self.ff.wait()
