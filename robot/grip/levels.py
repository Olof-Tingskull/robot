"""A thing's level from one check of its grip (robot/grip/levels.toml): "fails", "lifted", "rough" (done, untidily), "moves" or
"clean", and one plain sentence saying what a person watching would see."""
import math, re, tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent

HOW = {                                          # the ways the hand takes a thing, as a person would say it
    "side": "Taken round its side",
    "top": "Taken from above, round its top",
    "above": "Pinched from above with the fingertips",
    "over": "Whole hand over it from above",
    "lying": "Hand laid over it, fingers curled round it",
    "pinch": "Pinched from the side",
}
WHY = {                                          # a failed try's reason, as a person would say it
    "not lifted": "does not get it off the table",
    "never lifted": "never gets it off the table",
    "knocked over": "knocks it over",
    "dropped while carried": "drops it while carrying",
    "slipped in the hand": "it slips in the hand",
    "not held straight": "it turns or slides in the hand",
    "put down": "sets it down off its place",
    "left leaning": "leaves it leaning",
    "let go": "lets go of it above the table",
    "pressed with the thumb's sides, backs or nails": "the thumb presses with its side or back",
    "pressed with the fingers' sides, backs or nails": "the fingers press with their sides or backs",
    "the thumb pointed": "the thumb points backwards",
}


def limits():
    return tomllib.loads((HERE / "levels.toml").read_text())["limits"]


def why(reason):
    return next((plain for key, plain in WHY.items() if reason.startswith(key)), reason)


NOT_DONE = ("not lifted", "never lifted", "knocked over", "dropped while carried", "left leaning", "let go",
            "no clear way in", "the simulation broke", "the hand felt its thumb on its own finger")


def did(reasons, lim=None):
    """Whether a try that fails still got the job done (the owner, 2026-12-03): the thing lifted, carried and set
    down standing near its place, whatever rule was broken on the way. `reasons`: the judge's whole verdict, its
    reasons joined by "; " (hand-sim score.py: "slipped in the hand (1.6 mm, 5.1°); put down 15.5 mm off")."""
    lim = lim or limits()
    for r in reasons.split("; "):
        if r.startswith(NOT_DONE):
            return False
        off = re.match(r"put down ([0-9.]+) mm off", r)
        if off and float(off.group(1)) > lim["near_mm"]:
            return False
    return True


NOT_LIFTED = ("not lifted", "never lifted", "knocked over", "no clear way in", "the simulation broke")


def lifted(reason):
    """Whether a try that fails at least got the thing off the table, from the judge's first reason."""
    return not reason.startswith(NOT_LIFTED) and "; not lifted" not in reason and "; knocked over" not in reason


def level(check, lim=None):
    """`check`: {"passed", "of", "pushed_mm": [typical, worst], "after_mm": [typical, worst], "why": {reason: tries}}.
    Returns {"level", "says"}."""
    lim = lim or limits()
    passed, of = check["passed"], check["of"]
    if passed < of:
        if check.get("no_way"):
            return {"level": "fails", "says": "No way of gripping it could be worked out from this direction."}
        reasons = "; ".join(why(r) for r in check.get("why", {})) or "a try fails"
        rows = check.get("tries") or []
        rough = sum(1 for t in rows if not t["ok"] and t.get("did"))
        if rows and rough == of - passed:        # every try that fails still got it lifted and set down near its place
            return {"level": "rough", "says": f"Lifted and set down near its place every time, but untidily in {rough} of {of} tries: {reasons}."}
        up = sum(1 for t in rows if not t["ok"] and not t.get("did") and lifted(t.get("why", "not lifted")))
        if rows and rough + up == of - passed:   # every try at least gets it off the table
            return {"level": "lifted", "says": f"Gets it off the table every time, but does not finish in {up} of {of} tries: {reasons}."}
        also = (f" In {rough} more it is lifted and set down, but untidily." if rough else "") + \
               (f" In {up} it gets off the table but the try does not finish." if up else "")
        if passed == 0:                          # (a thing that is lifted and then slips is not "never off the table")
            if all(r.startswith(("not lifted", "never lifted")) for r in check.get("why", {})):
                return {"level": "fails", "says": "Never gets it off the table."}
            return {"level": "fails", "says": f"Fails every try: {reasons}.{also}"}
        return {"level": "fails", "says": f"Fails {of - passed} of {of} tries: {reasons}.{also}"}
    pushed, after = check["pushed_mm"][1], check["after_mm"][1]
    moved = []                                   # millimetres rounded away from the limit, so 10.3 never reads "10"
    if pushed > lim["pushed_mm"]:
        moved.append(f"pushed up to {math.ceil(pushed)} mm across the table while the hand closes")
    if after > lim["after_mm"]:
        moved.append(f"ends up to {math.ceil(after)} mm from where it was set down")
    if moved:
        return {"level": "moves", "says": "Lifted and set down every time, but " + " and ".join(moved) + "."}
    return {"level": "clean", "says": f"Lifted and set down every time. Pushed at most {math.floor(pushed)} mm while the "
            f"hand closes, ends at most {math.floor(after)} mm from where it was set down."}


WHERE = (("further from the palm", "nearer the palm"), ("further towards the little finger", "further towards the index finger"),
         ("nearer the wrist", "further out along the fingers"))


PLACE = {"same": "set down where it stood", "moved": "carried to another place"}


def where(really_mm):
    """A try's placement in plain words: where the thing really stands against where the hand believes it is, in the
    hand's own directions (out of the palm, index to little finger, to the wrist)."""
    if not really_mm or max(abs(x) for x in really_mm) < 0.5:
        return "exactly where the hand believes it is"
    k = max(range(3), key=lambda i: abs(really_mm[i]))
    return f"{abs(really_mm[k]):.0f} mm {WHERE[k][0 if really_mm[k] > 0 else 1]} than the hand believes"


def tries(check):
    """The 14 tries of a thing, for the website: each {"ok", "did", "lifted", "says"} (`did`: it fails, but the thing was
    lifted and set down near its place; `lifted`: it fails, but the thing got off the table), and one sentence on which of them fail."""
    rows = check.get("tries")
    if not rows:
        return None
    place = PLACE
    out = [{"ok": t["ok"], "did": bool(not t["ok"] and t.get("did")),
            "lifted": bool(not t["ok"] and not t.get("did") and lifted(t["why"])),
            "says": f"The thing {where(t['really_mm'])}; {place.get(t['place'], t['place'])}"
            + ("" if t["ok"] else (": lifted and set down, but untidily: " if t.get("did") else ": ") + why(t["why"]))} for t in rows]
    bad = {}
    for t in rows:
        if not t["ok"]:
            bad[where(t["really_mm"])] = bad.get(where(t["really_mm"]), 0) + 1
    if not bad or len(bad) * 2 >= len(rows) or all(not t["ok"] for t in rows):
        says = None
    else:
        says = ("Untidy" if all(t["ok"] or t.get("did") for t in rows) else "Fails") + " when the thing is " + "; ".join(bad) + "."
    return {"rows": out, "says": says}
