# Prompt for the next chat

Start the chat in `/Users/oloftingskull/Eget/robot` and paste this:

---

We are continuing my kitchen-robot work in this folder. You have no memory of the earlier chats; the repository holds
everything, so read before you do anything.

**Read first, in this order:** `CLAUDE.md`, `docs/owner.md`, `docs/plan.toml`, `docs/grip.toml`, `docs/lessons.md`,
`docs/history.md`. Then check that the website is up (http://localhost:8780; start it with `python3 web/server.py` if
not) and look at the Grip page and "How grip works" yourself, including a few films.

**Where it stands (21 November 2026):** grip is one function, asked every tick, with three orders from outside (take,
hold, put down). It gets a thing as numbers only: its shape, how it rests, its measurements. Never a name, and no rule
or number for one named thing. There are 50 designed things covering every shape and size. With one standard way of
gripping, 9 of the 50 pass every time and 41 fail. Inside, the function still leans on the old grip project in
`/Users/oloftingskull/Eget/hand-sim`, which must not be changed. Nothing is committed in this repository yet.

**What I want next:** make grip work kind by kind, with rules on measurements. Goal one is that every thing is gripped;
simpler code comes second. Start with tall standing things (salt shaker, bottles), unless I say another kind. For each
kind:

1. Look at the films of what happens now and say in plain words why it fails.
2. Work out the fix by calculation before trying it in the simulation.
3. Change it, run the check on that kind's things, and look at the films again. A run is good only if it looks like a
   person's hand doing it.
4. Run the check on everything and make sure nothing that passed got worse.
5. Update the website's words and the notes, then stop and report to me.

**How to report:** the big picture and a conclusion first, in plain physical words: what the hand and the thing do.
Never a name from the code, no list of everything you tried, few points. Things are named by my sorting (cylinder,
cuboid or sphere; flat, long or proportional; standing or lying; a size). The detail goes on the website, not in the
chat. Answer me in English; I mostly write Swedish voice notes with transcription errors, so read for the meaning.

**Rules that matter most:** do not commit unless I ask. My computer runs hot: at most 6 processes, long runs only at
night and only when I say so. Be honest about what the simulation does not capture. If "How grip works" stops matching
what you build, tell me and change the page before the code.

There are questions waiting for me on the website's "For you" page. Ask me about the ones that block you.
