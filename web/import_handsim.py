"""Brings today's grip results from the old grip project (hand-sim) into data/grip/, so the website can show them
before the grip work itself has moved here. Goes away when the grip's own tests write to data/grip/.

    python3 web/import_handsim.py

Reads (nothing is changed there): the things and their sizes, the latest check of each thing's best grip (the printed
output of hand-sim's tools/tune.py), and the film and picture of that grip. Writes data/grip/status.json and copies the
films and pictures into data/grip/films/ and data/grip/pictures/. Runs no simulation."""
import json, re, shutil, sys, tomllib
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = tomllib.loads((ROOT / "web" / "site.toml").read_text())
OLD = Path(SITE["handsim"]["folder"])

HEAD = re.compile(r"^(?P<name>.+): (?P<grip>\w+) from (?P<deg>-?\d+)°")
NUM = r"\s*(-?[\d.]+) \(\s*(-?[\d.]+)\)"
LINE = re.compile(rf"^\s+\{{.*?\}}\s+(?P<n>\d+)/(?P<of>\d+)\s+(?:never lifted|pushed{NUM}\s+slid{NUM}\s+turned{NUM}\s+"
                  rf"letting go{NUM}\s+after{NUM}\s+placed{NUM}\s+cost\s+(?P<cost>[\d.]+)(?:\s+\[(?P<why>.+): (?P<wn>\d+)\])?)")


def checks(path):
    """The checks in one printed output: {thing: {...}}; a thing's line with '{}' is the thing as its rules are now."""
    out, head = {}, None
    for text in path.read_text().splitlines():
        h, m = HEAD.match(text), LINE.match(text)
        if h:
            head = h
        elif m and head and text.lstrip().startswith("{}"):
            g = m.groups()
            pair = lambda i: [float(g[i]), float(g[i + 1])] if g[i] is not None else [0.0, 0.0]
            n, of = int(m["n"]), int(m["of"])
            why = {m["why"]: int(m["wn"])} if m["why"] else ({"never lifted": of} if g[2] is None else {})
            out[head["name"]] = {"grip": head["grip"], "from_deg": int(head["deg"]), "passed": n, "of": of,
                                 "pushed_mm": pair(2), "slid_mm": pair(4), "turned_deg": pair(6), "let_go_mm": pair(8),
                                 "after_mm": pair(10), "placed_mm": pair(12), "cost": float(m["cost"] or 99.0), "why": why}
    return out


def main():
    sys.path.insert(0, str(OLD))
    from handsim.config import objects                       # the things as hand-sim has them (guesses and measured)
    things = objects()
    best, when = {}, 0.0
    for name in SITE["handsim"]["checks"]:
        path = OLD / name
        when = max(when, path.stat().st_mtime)
        for thing, c in checks(path).items():
            old = best.get(thing)
            if old is None or (c["passed"], -c["cost"]) > (old["passed"], -old["cost"]):
                best[thing] = c
    missing = sorted(set(things) - set(best))
    if missing:
        raise SystemExit(f"no check found for: {', '.join(missing)}")
    out = ROOT / "data" / "grip"
    for sub in ("films", "pictures"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    media = OLD / SITE["handsim"]["media"]
    rows = []
    for name, o in things.items():
        c = best[name]
        stem = f"{name.replace(' ', '_')}_{c['grip']}_{c['from_deg']}"
        film, picture = media / "video" / f"{stem}.mp4", media / "img" / f"{stem}.jpg"
        for src, sub in ((film, "films"), (picture, "pictures")):
            if src.exists():
                shutil.copyfile(src, out / sub / src.name)
        rows.append({"name": name, "shape": o["shape"], "size_mm": [round(1000 * x, 1) for x in o["size_m"]],
                     "lying": bool(o.get("lying", False)), "weight_g": round(1000 * o["mass_kg"]),
                     "film": f"films/{film.name}" if film.exists() else None,
                     "picture": f"pictures/{picture.name}" if picture.exists() else None, **c})
    status = {"checked": datetime.fromtimestamp(when).strftime("%Y-%m-%d"), "hand": SITE["handsim"]["hand"],
              "films_from": SITE["handsim"]["films_from"], "source": str(OLD), "things": rows}
    (out / "status.json").write_text(json.dumps(status, indent=1))
    print(f"{len(rows)} things, {sum(r['film'] is not None for r in rows)} films, checked {status['checked']} → {out / 'status.json'}")


if __name__ == "__main__":
    main()
