"""Where the working time went, step by step: read from the chat sessions' own records (Claude Code keeps every
message and every command with its clock time, under ~/.claude/projects/), not from memory.

    python3 web/worklog.py            # writes data/work/time.json, which the website's Timeline shows

Every stretch of time between two entries of a session is one step of one of these kinds:

    thinking   the assistant reading a result and deciding what to do next, and writing its messages to the owner
    code       the assistant writing code (a change under robot/, sim/ or web/, or a script to try something)
    notes      the assistant writing notes or the website's words (docs/, CLAUDE.md, a README)
    runs       the simulation running: some things tried, one run traced or pictured, a calculation on the hand's map
    check      a check of all 50 things

Left out, as the owner asked (2026-11-23): the computer asleep (a silence of more than ten minutes) and the time a
finished report waits for an answer. So the steps add up to working time, not to the clock.

Marks are put on the line from the same record and from docs/log.toml and docs/checks.toml: the owner's messages,
what each piece of work came to, every check of all the things, every version of the hand."""
import json, re, sys, tomllib
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SESSIONS = Path.home() / ".claude" / "projects" / ("-" + str(ROOT).strip("/").replace("/", "-"))
KINDS = ("thinking", "code", "notes", "runs", "check")
LONG_S = 600.0          # a silence longer than this, with nothing running, is not work: the computer is asleep
BEHIND_S = 1200.0       # a command left running behind a finished turn is counted for at most this long
NOTES = re.compile(r"docs/|CLAUDE\.md|README|/memory/")
WRITES = re.compile(r"write_text\(|sed -i|cat > |\.open\(\"a\"\)|<<'EOF'")


def running_kind(name, given):
    """What the computer does while a command runs."""
    c = given.get("command", "") if name == "Bash" else ""
    if re.search(r"sim/check\.py\s+(--workers \d+\s*)?(--no-film\s*)?(>|2>|$|;|&&|\|)", c) or 'pgrep -f "sim/check' in c:
        return "check"
    if re.search(r"check\.py|unittest|sim\.run|\.venv/bin/python|\$\w+/\w+\.py|sim/\w+\.py|ffmpeg", c):
        return "runs"
    return "thinking"                                    # reading a file, looking at the website: part of the thinking


def writing_kind(blocks):
    """What the assistant was writing in the time before this entry of its own."""
    kind = None
    for b in blocks:
        if b.get("type") == "tool_use":
            given = b.get("input") or {}
            if b["name"] in ("Edit", "Write"):
                k = "notes" if NOTES.search(given.get("file_path", "")) else "code"
            elif b["name"] == "Bash" and WRITES.search(given.get("command", "")):
                c = given["command"]
                paths = re.findall(r"Path\(\"([^\"]+)\"\)|cat > (\S+)|sed -i '' (?:'[^']*' )?(\S+)", c)
                written = [x for p in paths for x in p if x]
                k = "notes" if written and all(NOTES.search(x) for x in written) else "code"
            else:
                k = "thinking"
            kind = k if kind in (None, "thinking") else kind
    return kind or "thinking"


def when(e):
    return datetime.fromisoformat(e["timestamp"].replace("Z", "+00:00")).timestamp()


def record():
    """The steps of every session in order, (start, end, kind); the owner's own messages, (time, words); and the
    times a report was finished."""
    steps, said, reported = [], [], []
    for path in sorted(SESSIONS.glob("*.jsonl")):
        rows = []
        for line in path.read_text().splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("timestamp") and e.get("type") in ("user", "assistant") and not e.get("isSidechain"):
                rows.append(e)
        rows.sort(key=when)
        running, behind, last, was = {}, {}, None, None
        for e in rows:
            t, body = when(e), (e.get("message") or {}).get("content")
            blocks = body if isinstance(body, list) else [{"type": "text", "text": body or ""}]
            mine = e["type"] == "assistant"
            ended = [i for b in blocks if b.get("type") == "text" for i in re.findall(r"<tool-use-id>(\w+)</tool-use-id>", b.get("text", ""))]
            if last is not None and t > last:
                heavy = lambda d: "check" if "check" in d.values() else "runs" if "runs" in d.values() else None
                if running:
                    k = heavy(running) or "thinking"
                elif was == "text" and not mine and heavy(behind) and any(i in behind for i in ended) and t - last <= BEHIND_S:
                    k = heavy(behind)                    # the turn ended with a check running behind, and this is its end
                elif t - last > LONG_S or (was == "text" and not mine):
                    k = None                             # asleep, or a finished message waiting for an answer
                else:
                    k = writing_kind(blocks) if mine else "thinking"
                if k:
                    steps.append((last, t, k))
            for i in ended:
                behind.pop(i, None)
            if mine:
                was = "text"
                for b in blocks:
                    if b.get("type") == "tool_use":
                        was = "tool"
                        k = running_kind(b["name"], b.get("input") or {})
                        (behind if (b.get("input") or {}).get("run_in_background") else running)[b["id"]] = k
                        if b["name"].endswith("wrap_up"):
                            reported.append(t)
            else:
                was = "user"
                for b in blocks:
                    if b.get("type") == "tool_result":
                        running.pop(b.get("tool_use_id"), None)
                    elif b.get("type") == "text":
                        text = re.sub(r"</?pasted_content[^>]*>", " ", b.get("text", ""))
                        if "<tool-use-id>" not in text and not e.get("isMeta") and not text.lstrip().startswith(
                                ("This session is being continued", "<system-reminder>", "[Request interrupted", "<task-notification>", "[Image")):
                            said.append((t, " ".join(text.split())[:140]))
            last = t
    return sorted(steps), sorted(said), sorted(reported)


def build():
    steps, said, reported = record()
    log = tomllib.loads((ROOT / "docs" / "log.toml").read_text())
    checks = tomllib.loads((ROOT / "docs" / "checks.toml").read_text()).get("check", [])
    at = lambda iso: datetime.fromisoformat(iso if len(iso) > 10 else iso + "T00:00+01:00").timestamp()
    work = sorted(log["work"], key=lambda w: at(w["began"]))
    marks = []
    for t, words in said:                                # the owner's own words; a piece of work that begins there has them in English
        piece = next((w for w in work if abs(at(w["began"]) - t) < 90), None)
        marks.append({"at": t, "kind": "you", "words": piece["asked"] if piece else words})
    for i, w in enumerate(work):                         # what a piece came to, where its last report was finished
        a, b = at(w["began"]), at(work[i + 1]["began"]) if i + 1 < len(work) else float("inf")
        ends = [t for t in reported if a <= t < b]
        if w.get("result") and (ends or w.get("timed") is False):
            marks.append({"at": ends[-1] if ends else a, "kind": "done", "words": w["what"], "outcome": w.get("outcome", "")})
    for c in checks:
        marks.append({"at": at(c["when"]), "kind": "check", "words": f"{c['every_time']} of {c['things']} things every time",
                      "every_time": c["every_time"], "things": c["things"]})
    for h in log.get("hand", []):
        marks.append({"at": at(h["since"]), "kind": "hand", "words": h["name"], "what": h["what"]})
    out, total = [], 0.0                                 # neighbours of a kind joined; a sliver joins what came before it
    for s, e, k in steps:
        d = (e - s) / 60.0
        if out and (out[-1]["kind"] == k or d < 0.2) and s - out[-1]["end"] < 1.0:
            out[-1]["minutes"] += d
            out[-1]["end"] = e
        else:
            out.append({"start": s, "end": e, "minutes": d, "kind": k})
    for o in out:
        o["minutes"] = round(o["minutes"], 2)
        total += o["minutes"]
    return {"made": datetime.now(timezone.utc).isoformat(timespec="seconds"), "kinds": KINDS, "steps": out,
            "marks": sorted(marks, key=lambda m: m["at"]), "minutes": round(total, 1)}


if __name__ == "__main__":
    data = build()
    out = ROOT / "data" / "work" / "time.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=1))
    use = {k: sum(s["minutes"] for s in data["steps"] if s["kind"] == k) for k in KINDS}
    print("→", out, f"\n{data['minutes'] / 60:.1f} h of work in {len(data['steps'])} steps:", ", ".join(f"{k} {v:.0f} min" for k, v in use.items()))
    for m in data["marks"]:
        print("  ", datetime.fromtimestamp(m["at"]).strftime("%d %b %H:%M"), m["kind"], "|", m["words"][:80])
