"""Everything the website shows, as one piece of data (the page asks for it at /api/status): the plan's plain words
(docs/plan.toml), how grip works (docs/grip.toml), the designed things by kind and size (sim/world) with each thing's
level (robot/grip/levels.py) once it has been tried, and the old project's 81 things as they stood (data/grip/)."""
import json, math, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sim.world import groups                     # noqa: E402
from robot.grip import levels                    # noqa: E402

LEVELS = [                                       # in the order shown, worst last
    {"key": "clean", "name": "Clean", "means": "Lifted and set down every time, and the thing stays where it is."},
    {"key": "moves", "name": "Moved on the table", "means": "Lifted and set down every time, but the hand pushes it "
     "more than {pushed} mm while closing, or it ends more than {after} mm from where it was set down."},
    {"key": "rough", "name": "Done, untidily", "means": "Lifted, carried and set down standing within {near} mm of its place every "
     "time, but in at least one try it slips or turns in the hand, is pressed with the wrong side of a finger, or ends off its place."},
    {"key": "lifted", "name": "Lifted", "means": "Gets it off the table every time, but at least one try does not finish: "
     "it is dropped, left leaning, or set down far from its place."},
    {"key": "fails", "name": "Fails", "means": "At least one of the tries never gets it off the table."},
    {"key": "untried", "name": "Not tried yet", "means": "No run of it yet."},
    {"key": "later", "name": "For another grip", "means": "Too low or too thin to take straight off the table: to be drawn to the table's edge and taken from below. Not built, and not counted here."},
]
ORDER = {"fails": 0, "lifted": 1, "rough": 2, "moves": 3, "clean": 4, "untried": 5, "later": 6}


def cap(s):
    return s[:1].upper() + s[1:]


def slug(*words):
    return "-".join("".join(ch if ch.isalnum() else "-" for ch in w.lower()).strip("-").replace("--", "-") for w in words)


def summary(things):
    n = {k: sum(t["level"] == k for t in things) for k in ORDER}
    if n["untried"] == len(things):
        return "Not tried yet."
    if len(things) == 1:
        return {"clean": "Clean.", "moves": "Moved on the table.", "rough": "Done, untidily.", "lifted": "Lifted.", "fails": "Fails.", "later": "For another grip."}[things[0]["level"]]
    if n["clean"] == len(things):
        return f"All {len(things)} are clean."
    if n["moves"] == len(things):
        return f"All {len(things)} are lifted every time, and all {len(things)} are moved on the table."
    parts = [f"{n['clean']} clean" if n["clean"] else "", f"{n['moves']} moved on the table" if n["moves"] else "",
             f"{n['rough']} done untidily" if n["rough"] else "", f"{n['lifted']} lifted" if n["lifted"] else "", f"{n['fails']} failing" if n["fails"] else "", f"{n['untried']} not tried yet" if n["untried"] else "", f"{n['later']} for another grip" if n["later"] else ""]
    return ", ".join(p for p in parts if p) + "."


def grid(rows, prefix):
    """The things by shape, kind (proportions and how it rests) and size. `rows`: things as sim/world/things.toml has
    them, each with `level`, `says`, `how` and maybe `film`, `picture`."""
    rules, by = groups.rules(), {}
    for t in rows:
        g = groups.group(t, rules)
        by.setdefault((g["shape"], g["form"], g["rests"], g["size"]), []).append({
            "name": t["name"], "level": t["level"], "says": t["says"], "how": t["how"], "measured": g["measured"],
            "weight_g": t["weight_g"], "size": g["size"], "film": t.get("film"), "picture": t.get("picture"), "story": t.get("story"), "forces": t.get("forces"),
            "film_says": t.get("film_says"), "works": t.get("works"), "beside": t.get("beside"),
            "tries": t.get("tries")})
    words = [w for w, _ in rules["size"]["words"]]
    shapes = []
    for s in rules["shape"]:
        out = []
        for k in (k for k in groups.kinds(rules) if k["shape"] == s["name"]):
            label = ", ".join(x for x in (k["form"], k["rests"]) if x)
            cells = []
            for w in words:
                things = sorted(by.get((k["shape"], k["form"], k["rests"], w), []), key=lambda t: (ORDER[t["level"]], t["name"]))
                cells.append({"size": w, "id": slug(prefix, s["name"], label, w), "things": things,
                              "summary": summary(things) if things else ""})
            every = [t for c in cells for t in c["things"]]
            out.append({"id": slug(prefix, s["name"], label), "label": label, "means": k["means"], "cells": cells,
                        "things": len(every), "like": [t["name"] for t in every][:4],
                        "summary": summary(every) if every else "Nothing of this kind yet."})
        shapes.append({"name": s["name"], "what": s["what"], "rows": out})
    every = [t for s in shapes for r in s["rows"] for c in r["cells"] for t in c["things"]]
    lim = levels.limits()
    lv = [{**L, "means": L["means"].format(pushed=math.floor(lim["pushed_mm"]), after=math.floor(lim["after_mm"]), near=math.floor(lim["near_mm"])),
           "count": sum(t["level"] == L["key"] for t in every)} for L in LEVELS]
    tops = [top for _, top in rules["size"]["words"]]
    sizes = [{"word": w, "means": (f"under {tops[0]:.0f} mm" if i == 0 else f"{tops[i - 1]:.0f} mm and over" if not tops[i]
                                   else f"{tops[i - 1]:.0f} to {tops[i]:.0f} mm")} for i, w in enumerate(words)]
    return {"things": len(every), "levels": [L for L in lv if L["count"]], "shapes": shapes, "sizes": sizes,
            "size_by": rules["size"]["by"],
            "empty": [f"{s['name'].lower()}, {r['label']}" for s in shapes for r in s["rows"] if not r["things"]]}


WAYS = [                                         # the ways of gripping there are, each with its own results and films (sim/check.py --by)
    {"key": "grip", "name": "The function", "page": "grip", "folder": "", "what": "The rules written by hand."},
    {"key": "network", "name": "The network", "page": "net", "folder": "network",
     "what": "The neural network in the function's place: no plan and no rules, taught by the function."},
    {"key": "mover", "name": "The mover", "page": "mover", "folder": "mover",
     "what": "The function decides the steps; a network moves the hand."},
]


def grip(plan, by="grip", which="designed"):
    """A set of things tried with one way of gripping (`by`: a key of WAYS): the designed things, or those in between
    (sim/world/between.toml). A thing's level comes from that way's results.json (sim/check.py --by … --set …)."""
    way = next(w for w in WAYS if w["key"] == by)
    path = ROOT / "data" / "grip" / way["folder"] / ("" if which == "designed" else which) / "results.json"
    done = json.loads(path.read_text()) if path.exists() else {"things": {}}
    lim, rows = levels.limits(), []
    for t in (groups.things() if which == "designed" else groups.between()):
        c = done["things"].get(t["name"])
        lv = levels.level(c, lim) if c else {"level": "untried", "says": "Not tried yet."}
        if t.get("later"):                            # not to be taken straight off the table at all (sim/world/things.toml)
            lv = {**lv, "level": "later", "says": "To be drawn to the table's edge and taken from below; that grip is not built. "
                                                  "Taken straight off the table, as the film shows: " + lv["says"][:1].lower() + lv["says"][1:]}
        came = "the hand comes from " + ("above" if t["from"] == "above" else "the side")
        how = (c["plain"] + "; " + came) if c and c.get("plain") else cap(came)
        if by != "grip":                              # (the plain words of a try are the function's plan: not this way's)
            how = ("The function decides the steps and the mover moves the hand; " if by == "mover" else way["name"] + " decides every move; ") + came
        # of a thing that fails only sometimes, the film is of a try that fails, with one that works beside it
        said = lambda f, word: f"A try that {word}: the thing {levels.where(f['try']['really_mm'])}, {levels.PLACE[f['try']['place']]}."
        works = c and c.get("works")
        tries = c and levels.tries(c)
        for row, raw in zip((tries or {}).get("rows", []), (c or {}).get("tries") or []):    # a film of each try, where the check made one
            row.update(film=raw.get("film"), story=(raw.get("story") or {}).get("events"), forces=raw.get("forces"))
        shown = c and (c.get("try") or {}).get("n")      # the try whose film is the thing's own
        rows.append({**t, **lv, "how": how, "tries": tries and {**tries, "shown": shown},
                     "beside": beside(t["name"]) if c and c.get("no_way") and by == "grip" and which == "designed" else None,
                     "film": c and c.get("film"), "picture": c and c.get("picture"),
                     "story": c and (c.get("story") or {}).get("events"), "forces": c and c.get("forces"),
                     "film_says": said(c, "works" if c["try"]["ok"] else "fails") if c and c.get("try") and 0 < c["passed"] < c["of"] else None,
                     "works": {"film": works["film"], "says": said(works, "works")} if works else None})
    return {**plan, **grid(rows, way["page"] + ("" if which == "designed" else "-" + which)), "checked": done.get("checked")}


def beside(name):
    """A thing with no way of gripping, drawn beside the hand (sim/beside.py), if the pictures have been made."""
    path = ROOT / "data" / "grip" / "beside" / f"{''.join(ch if ch.isalnum() else '_' for ch in name)}.json"
    return json.loads(path.read_text()) if path.exists() else None


def old():
    """The old project's 81 things as they stood, each with its own numbers found by a search (the archive)."""
    path = ROOT / "data" / "grip" / "status.json"
    if not path.exists():
        return {"missing": "Nothing brought in: run  python3 web/import_handsim.py"}
    data, lim, rows = json.loads(path.read_text()), levels.limits(), []
    for t in data["things"]:
        rows.append({**groups.from_handsim(t), **levels.level(t, lim), "how": levels.HOW.get(t["grip"], t["grip"]),
                     "film": t["film"] and "/data/grip/" + t["film"], "picture": t["picture"] and "/data/grip/" + t["picture"]})
    return {**grid(rows, "old"), "checked": data["checked"], "hand": data["hand"], "films_from": data["films_from"]}


# The kinds of step on the Timeline, as it names them (web/worklog.py says how each is told from the record).
STEPS = [("thinking", "Thinking"), ("code", "Writing code"), ("notes", "Writing notes"), ("runs", "Runs"), ("check", "Check of all 50")]


def log():
    """The Timeline: every step of the work and the marks on it, measured from the chat's own record
    (web/worklog.py: worked out again when that record, the log or the checks have changed since the last time)."""
    import importlib
    from web import worklog
    importlib.reload(worklog)                            # the server runs for days: a change to that file must show without a restart
    path = ROOT / "data" / "work" / "time.json"
    try:
        sources = list(worklog.SESSIONS.glob("*.jsonl")) + [ROOT / "docs" / "log.toml", ROOT / "docs" / "checks.toml", ROOT / "web" / "worklog.py"]
        if not path.exists() or path.stat().st_mtime < max(f.stat().st_mtime for f in sources):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(worklog.build(), indent=1))
        data = json.loads(path.read_text())
    except Exception as e:                               # the record is the chat program's own file: if it cannot be read, say so
        return {"error": str(e), "steps": [], "marks": [], "kinds": []}
    return {"steps": data["steps"], "marks": data["marks"], "minutes": data["minutes"],
            "kinds": [{"key": k, "name": n} for k, n in STEPS]}


def grown(path):
    """The network grown size by size (sim/grow.py), taught only by watching: at each size how far its answer is from
    the function's at a typical moment (the strings in hundredths of their travel, the thumb's angles in degrees, the
    wrist's step in mm a tick), on the tries it was taught and on those kept out, and for some sizes the tries it
    passes in the function's place. None before it has been run."""
    if not path.exists():
        return None
    far = lambda r: [round(100.0 * r["parts"][0]["typical"], 3), r["parts"][1]["typical"], r["parts"][2]["typical"]]
    out = []
    for s in json.loads(path.read_text()):
        i = s.get("in_charge")
        out.append({"layers": s["layers"], "weights": s["weights"], "taught": far(s["taught"]), "kept_out": far(s["kept_out"]),
                    "in_charge": i and {"things": i["things"], "every_try": i["every_try"],
                                        "tries_ok": i["taught_tries"][0] + i["kept_out_tries"][0], "tries": i["taught_tries"][1] + i["kept_out_tries"][1]}})
    return out


def network():
    """The neural network that copies grip, as it stands: what sim/train.py measured and what sim/trynet.py found with
    it in grip's place (data/grip/network/). None before it has been trained on this computer."""
    path = ROOT / "data" / "grip" / "network"
    if not (path / "report.json").exists():
        return None
    r = json.loads((path / "report.json").read_text())
    tries = json.loads((path / "tries.json").read_text()) if (path / "tries.json").exists() else {}
    turns = json.loads((path / "turns.json").read_text()) if (path / "turns.json").exists() else []
    return {"things": r["things"], "examples": r["examples"], "asked": r["asked"], "answers": r["answers"], "layers": r["layers"],
            "copies": r.get("a_try_kept_out"), "turns": turns, "grown": grown(path / "grow" / "grow.json"),
            "tried": len(tries), "every_try": sum(1 for v in tries.values() if all(x["ok"] for x in v)),
            "lifted": sum(1 for v in tries.values() if any(x["lifted"] for x in v)),
            "tries": sum(len(v) for v in tries.values()), "tries_ok": sum(x["ok"] for v in tries.values() for x in v)}


def mover():
    """The mover as taught (robot/grip/mover.py): how many moments it was taught, and how closely it copies the
    function on the tries taught and on the tries kept out (sim/mover.py `off`). None before it is trained here."""
    path = ROOT / "data" / "grip" / "network" / "mover" / "off.json"
    if not path.exists():
        return None
    r = json.loads(path.read_text())
    part = lambda k, i: r[k]["parts"][i]["typical"]
    return {"moments": r["taught"]["ticks"], "tries": r["taught"]["tries"], "kept_out": r["kept_out"]["tries"],
            "strings": [part("taught", 0), part("kept_out", 0)], "wrist": [part("taught", 2), part("kept_out", 2)]}


def rough(plan):
    """The function in a rough world (sim/rough.py): for each kind of trouble (web/site.toml [[rough]], in plain
    words) how many tries pass now, how many passed before the function was changed for it (data/grip/rough/before/),
    and which things still fail. A pass of a few things only (`…__some.json`) is shown as that."""
    folder = ROOT / "data" / "grip" / "rough"
    site = tomllib.loads((ROOT / "web" / "site.toml").read_text())

    def read(path):
        if not path.exists():
            return None
        d = json.loads(path.read_text())["tries"]
        return {"pass": sum(x["ok"] for v in d.values() for x in v.values()), "tries": sum(len(v) for v in d.values()),
                "things": len(d), "every_try": sum(all(x["ok"] for x in v.values()) for v in d.values()),
                "fails": [{"thing": t, "why": sorted({(x.get("why") or "").split(";")[0].split(" (")[0] for x in v.values() if not x["ok"]})}
                          for t, v in sorted(d.items()) if not all(x["ok"] for x in v.values())]}

    rows = []
    for r in site.get("rough", []):
        now, few, before = read(folder / f"{r['key']}.json"), read(folder / f"{r['key']}__some.json"), read(folder / "before" / f"{r['key']}.json")
        if now or few or before:
            rows.append({**r, "now": now, "few": None if now else few, "before": before})
    return {"rows": rows, "things": max([x["things"] for r in rows for x in (r["now"], r["few"], r["before"]) if x] or [0]), **plan.get("rough", {})}


def build():
    plan = tomllib.loads((ROOT / "docs" / "plan.toml").read_text())
    how = tomllib.loads((ROOT / "docs" / "grip.toml").read_text())
    import importlib
    from web import inside
    importlib.reload(inside)                             # (the server runs for days: a change to that file must show without a restart)
    by = {w["key"]: {"designed": grip({}, w["key"]), "between": grip({}, w["key"], "between")} for w in WAYS}
    return {"grip": grip(plan["grip"]), "ways": [{k: w[k] for k in ("key", "name", "page", "what")} for w in WAYS], "by": by,
            "old": old(), "how": {**how, "net": network(), "mover": mover()}, "stability": plan["stability"],
            "questions": plan.get("question", []), "log": log(), "inside": inside.build(), "rough": rough(plan)}


if __name__ == "__main__":
    print(json.dumps(build(), indent=1)[:3000])
