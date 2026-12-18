"""What the function's notebook holds, sorted by how each entry changes (the owner, 2026-12-04: "what does the
notebook consist of? I have to understand it"). Read off grip's own recorded tries, its notebook at every tick
(data/grip/network/twin/notes/, written by `python sim/twin.py notes`); no simulation.

    python sim/notebook.py        writes data/grip/notebook.json (half a minute), which "How it is built" shows

Each entry (a number, or a word such as which step it is in) is one of:

    same       the same in every recorded try: a setting from a file, copied in
    start      written at the first tick of "take", different from thing to thing, never changed after: the plan
    later      written once, later, when something is felt, and only carried after
    moments    changed now and then: when a step begins or something happens (at most a dozen times in nine tries of ten)
    clock      counts up by one tick at a time
    ticks      changed on most ticks

The closings' settings from the old project's files (`fn.state.c`, `fn.state.p`: the same in every try) are not in the
recorded notebooks; they are counted from one plan of each closing."""
import collections, glob, json, os, re, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
try:
    import mujoco  # noqa: F401
except ModuleNotFoundError:
    py = tomllib.loads((ROOT / "old.toml").read_text())["handsim"]["python"]
    os.execv(py, [py, *sys.argv])

import numpy as np                                       # noqa: E402

NOTES = ROOT / "data" / "grip" / "network" / "twin" / "notes"
EXAMPLES = ROOT / "data" / "grip" / "examples"
OUT = ROOT / "data" / "grip" / "notebook.json"
DT = 0.01                                                # one tick (sim/physics: 100 a second)
FEW = 12                                                 # "now and then": at most this many changes in nine tries of ten
NOT_KEPT = ("way.plain",)                                # words for people, not used by the function
WHOLE = ("path.",)                                       # entries that are one thing: the path is written whole when a step begins
RANK = ["ticks", "clock", "moments", "later", "start", "same"]


def group(path):
    """An entry's group: its path without the numbers of a list (at.0.1 → at)."""
    return re.sub(r"\.\d+", "", path)


def sort():
    files = sorted(NOTES.glob("*.npz"))
    nums = collections.defaultdict(lambda: {"ch": [], "ticks": 0, "clock": 0, "vals": set(), "late": 0, "tries": 0, "by": set()})
    words = collections.defaultdict(lambda: {"ch": [], "vals": set(), "late": 0, "tries": 0, "by": set()})
    per = collections.defaultdict(list)                  # closing → how many numbers one try holds
    for f in files:
        with np.load(f) as z:
            nk, sk, n, s = json.loads(str(z["nk"])), json.loads(str(z["sk"])), z["nums"], z["strs"]
        kind = next((w for w in s[:, sk.index("fn.kind")] if w not in ("", "<none>")), "") if "fn.kind" in sk else ""
        held = 0
        for i, k in enumerate(nk):
            v = n[:, i]
            ok = ~np.isnan(v)
            if not ok.any():
                continue
            held += 1
            e = nums[k]
            both, d = ok[1:] & ok[:-1], np.diff(v)
            e["tries"] += 1
            e["ch"].append(int((both & (d != 0)).sum()))
            e["ticks"] += int(ok.sum())
            e["clock"] += int((both & (np.abs(d - DT) < 1e-9)).sum())
            e["late"] += int(np.argmax(ok)) > 1          # (row 0 is the empty notebook before the first tick)
            e["by"].add(kind)
            if len(e["vals"]) < 2:
                e["vals"] |= set(np.round(v[ok], 9).tolist())
        per[kind].append(held)
        for i, k in enumerate(sk):
            if k in NOT_KEPT:
                continue
            col = s[:, i]
            have = (col != "") & (col != "<none>")
            if not have.any():
                continue
            e = words[k]
            e["tries"] += 1
            e["ch"].append(int(((col[1:] != col[:-1]) & have[1:] & have[:-1]).sum()))
            e["vals"] |= set(col[have].tolist())
            e["late"] += int(np.argmax(have)) > 1
            e["by"].add(kind)

    def kind_of(e, clocks=True):
        ch = np.array(e["ch"])
        if ch.sum() == 0:
            return "later" if e["late"] > e["tries"] / 2 else "same" if len(e["vals"]) == 1 else "start"
        if clocks and e["clock"] > 0.8 * ch.sum():
            return "clock"
        return "moments" if np.percentile(ch, 90) <= FEW else "ticks"

    entries = {k: {"kind": kind_of(e), "closings": sorted(e["by"] - {""})} for k, e in nums.items()}
    for k in entries:                                    # (a path is one thing, written whole when a step begins)
        if k.startswith(WHOLE) and entries[k]["kind"] != "clock":
            entries[k]["kind"] = "moments"
    # words with a "nothing yet" that only say whether numbers are there are not entries of their own
    said = {k: {"kind": kind_of(e, False), "closings": sorted(e["by"] - {""}), "values": sorted(e["vals"])}
            for k, e in words.items() if set(e["vals"]) - {"", "<none>"} and not any(n.startswith(k + ".") or n == k for n in nums)}
    return entries, said, {k: int(np.median(v)) for k, v in per.items() if k}, len(files)


def settings():
    """How many settings each closing copies in from the old project's files (one plan of each)."""
    from robot.grip import network as N, ways
    out = {}
    for f in sorted(EXAMPLES.glob("*__00.npz")):         # (a plan takes a second or two: stop at one of each closing)
        with np.load(f) as z:
            given, first = json.loads(str(z["given"])), z["ticks"][0]
        thing = N.sense_of(first)["thing"]
        w = ways.way(given, list(thing[0]), list(thing[1]))
        fn = w.get("fn") or {}
        if not fn or fn["kind"] in out:
            continue
        def n(v):
            return sum(n(x) for x in v.values()) if isinstance(v, dict) else sum(n(x) for x in v) if isinstance(v, (list, tuple)) else 1
        out[fn["kind"]] = sum(n(fn["state"][k]) for k in ("c", "p") if k in fn["state"])
        if len(out) == 4:
            break
    return out


def main():
    entries, said, per, tries = sort()
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    fixed = old.get("settings") if old.get("settings") and "--settings" not in sys.argv else settings()
    OUT.write_text(json.dumps({"tries": tries, "entries": entries, "words": said, "per_closing": per, "settings": fixed}, indent=1))
    c = collections.Counter(e["kind"] for e in entries.values())
    print(f"{tries} tries; numbers by kind: {dict(c)}; words: {len(said)}; one try holds (by closing) {per}; "
          f"settings from the old project's files, by closing: {fixed}")


if __name__ == "__main__":
    main()
