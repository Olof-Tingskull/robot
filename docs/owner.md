# The owner: how they work and what they have asked for

Things the owner has said over the autumn of 2026, in the old projects and here, that still hold. A new chat has none
of the earlier chats' memory: this file is it. Each point has its date and its reason; when the owner says otherwise,
change the point and note when.

## How they follow the work

- **They do not read the code or the terminal.** They say what to do, mostly in Swedish voice notes (transcribed
  automatically, full of errors: read for the meaning), and they read a report and look at the website.
- **They judge by eye.** A film or a picture of the hand tells them more than any number (2026-10-26: "du ser ju inte
  riktigt"). A bare count ("it grips 7 of 9") says nothing to them: they want to see which things, and how each grip
  looks (2026-11-06).
- **They like visibility** (2026-11-03): every new part or side project gets its place on the website, with its latest
  results, pictures or films, and what is not done.
- **Pictures for looking closely**: no perspective (things must not get smaller with distance, and a tall thing seen
  from above must not hide the fingers), and no glare from above (2026-11-21). `sim/look.py` does both.
- **They ask what a number means** (2026-11-21: "what is the difference between the 14 trials? why doesn't it fail
  sometimes?"). Say on the page itself what was varied and that nothing is random.
- **They liked pages where they mark each picture or film** "Looks right" or "Weird", with a note (2026-11-06). The
  website cannot take their answers yet; that is worth building.
- **They want to see where the time goes and where the project stands** (2026-11-23: "vi har för dålig koll": a
  run takes a second, so why does a piece of work take 40 minutes?). The website's Timeline is their design, said three
  times before it was right: one unbroken line down the middle of the page, newest at the top, as long as the work
  took, its colour what was being done (thinking, writing code, writing notes, runs, checks; sleep and waiting left
  out, shown as a small squiggle on the line). Marks are ticks across the line with a small box beside it: what
  they wrote on the right, what was achieved and the hand's versions on the left. Never rows, cards, a table or
  totals: "nu ser det ut som en tabell". Keep `docs/log.toml` up to date (an entry when a piece begins,
  its result when it is reported); the check writes `docs/checks.toml` itself.
- **The website: little text, one title a page, and nothing that is not kept up to date** (2026-11-23: "det är för
  mycket text på den här jävla sidan", "tre stycken småtitlar"; and they found two questions on the "For you" page
  that they had already answered). No small label above a title and no subtitle under it. A question goes off the
  page the moment it is answered, also when the answer comes in passing. Keep the site at the level that can be kept
  true continuously: numbers and marks made from data rather than paragraphs written by hand. "How grip works" may
  stay long: it is the documentation.
- **In the grid of things, a mark goes straight to the thing, and Back returns to the same place in the grid**
  (2026-11-23). No list page in between.
- **Look from every angle before saying how a thing is gripped** (2026-11-23, of the cucumber: "du pinchar på sidan
  av gurkan. Greppa den lite under"). They saw in one film what the notes had not said plainly.
- **Reports** (asked 2026-11-03, 11-05 and, tired of asking, 11-21): see "How to report to the owner" in `CLAUDE.md`.
  Short notes between commands are noise to them.
- **The film of every try** (2026-11-30, of the macaron that fails 4 of 14: "hade varit nice om jag kunde se videon
  för varje försök"). A thing that fails any try has all 14 filmed; on its page each try's mark is a button.
- **A thing with no way of gripping: show it beside the hand** (2026-11-30: "vill jag gärna se hur dem ser ut
  relativt handen så jag kan lista ut varför"). They want to work out the way themselves; give them the picture
  to scale (`sim/beside.py`), not only the sentence that there is no way.
- **They want to be the architect** (2026-11-21): they must understand how a part works, in their own words, before it
  is built on. `docs/grip.toml` ("How grip works" on the website) is that for grip; keep it true, and write the same
  for the next part before building it.

## How they want the work done

- **One thing at a time, from the top of the grid down, until every one is solved** (2026-11-23: "gå igenom bara en
  i taget uppifrån och ner och bara lösa alla"), looking closely from every side at the moments that matter, not
  every frame. They think the assistant works half blind: it reads numbers and a few stills, and they saw in seconds
  what it had missed (the cucumber pinched at its sides; the hand tipped by the long thumb; the thumb kicking a
  round thing as it lets go). "Då måste vi komma på något bättre sätt": build better ways of seeing a grip before
  more rules. This replaces "kind by kind" as the order of work.
- **Lift it a little first, and learn from each loss** (2026-11-24): for a thing with no way of gripping yet,
  "börja med att försöka få upp den lite ... när du tappar den, titta varför du tappar den och vad du kan ändra
  för att lösa det. Det måste på något sätt ha kunnat vara ett sånt självreglerande system". A short try (take it,
  raise it a little), read how high it came and what let go of it, change one thing, again. `sim/lift.py` does
  the try and the reading.
- **Kind by kind, and stop after each** (2026-11-21): for one kind of thing, say from the films why it fails, work
  out the fix by calculation, change it, check that kind and look at its films, check everything so that nothing that
  passed got worse, update the website and the notes, then stop and report. Goal one is that every thing is gripped;
  simpler code comes second.
- **When asked which kind next: "you choose"** (2026-11-21). Pick the next kind yourself, say which and why, and go on.
- **"I don't have time to answer questions, keep working"** (2026-11-22): when a report ends in a question and they
  do not answer it, go on with what was suggested, kind after kind, and keep each report short. Questions that can
  wait go on the website's "For you" page.
- **Committing** (2026-11-21: "we can do that later"; 2026-12-18, tired of being reminded: "maybe we should set up a
  repository just so you stop talking about that", and then yes to a first commit). Commit only when they say so, do
  not remind them, and never push unasked. They are making a repository to push to themselves.
- **The page before the code** (2026-11-21): if "How grip works" stops matching what is being built, tell them and
  change the page first.

- **Calculate before trying** (2026-10-23, after a hundred trial runs of one motion: "borde man inte kunna räkna på
  det?"). Work out the geometry first, draw the map, then confirm with a few runs.
- **Look before reporting** (2026-10-25, twice): look at stills of the moments that matter, from the side that shows
  the thumb. A pass on the numbers with a hand that looks wrong is not done. "Looking" means judging whether it looks
  like a person's hand doing it.
- **Judge the whole way, not the end** (2026-10-24): four faults were plain in the films while the tasks said "OK". A
  thing that is tilted, dragged or flicked on the way is a failure even if it ends in the right place.
- **Say "simulation data"** (2026-10-25), never "truth" or "ground truth": it is only the simulation's data, and later
  it will come from a camera and be wrong.
- **Fix it in the body when the motion should be impossible** (2026-11-05): a thumb that could fold backwards was to be
  made unable to by its joints, not forbidden by a limit in the software.
- **The computer runs hot** (2026-11-06): long all-core runs only at night and only when asked, at most 6 processes.
  Short checks of ten to fifteen minutes by day are fine. Ask before anything longer than about twenty minutes.
- **Their effort is the scarce thing** (2026-11-12): do not ask them for steps, names or forms. From a free video of
  their own hand, work out yourself what the things are and how they are gripped.

- **The function first, and in a rough world** (2026-12-17): "om det är så att funktionen failar när det är 2 mm
  snett, då måste vi göra funktionen bättre. Det måste ju vara mål 1. Lägg på någon form av noise ... testa sämre
  servon och massa olika noise och grejer." A grip that only works when everything is exact is not done; the
  networks wait until the function bears a wrist, motors and senses that are a little wrong (`sim/rough.py`).

## What a good grip is

- **The thing moves and turns with the hand. Nothing else really matters** (2026-11-03). They have had this
  conversation with many chats, and each time it ended in many numbers and a grip no person would use.
- **A person's hand is the yardstick for how a grip looks** (2026-11-12, from their review of the films):
  - it presses with the inside of the thumb and of the fingers, never a side, a back or a nail;
  - the thumb never points backwards towards the wrist, and its tip and last joint are used;
  - fingers are not bent hard before they reach the thing;
  - from above is a pinch: fingers and thumb pointing down, meeting inside to inside;
  - a thing is always set down, never dropped; a round thing may roll;
  - a long thing stays straight in the hand (2026-11-18: "it's not even close to straight");
  - the thumb opposite the middle of the row of fingers where that helps (2026-11-18).
- **The hand's own proportions are not to be copied from a person's** (2026-11-18): the long thumb stays.
- **Hand 3** (2026-11-23, the night): "gör handen stark ... vi ska kunna bära någonting med handen som väger upp
  till 1 kg", and the thumb as long as the fingers ("en jättestor förändring att bara göra så att tummen är lika lång
  som fingrarna"). They assume ideal servos: do not hold the hand back by a weak motor. They also asked whether a
  real thumb is not longer than the fingers when measured from the bone inside the hand: it is (about 1.3 times the
  index finger's free length, the same as this hand's old thumb), but that bone lies along the palm and swings in
  front of it; a thumb standing straight out of the palm, as this one does, must be about as long as the fingers.
- **Keep the eyes on the goal** (2026-11-23): "vi måste kunna lösa alla de här greppen, det måste gå snabbare, och
  det måste ta oss framåt". When they come in frustrated about one thing, do not only fix that thing: say where the
  whole stands and what gets every grip solved sooner.
- **Ways of seeing a grip that are not only pictures** (2026-11-23): forces, the thing's turning, speed and place,
  the hand's forces, as something the assistant reads well; pictures with the pressing parts coloured by force;
  several measures put together into one; and for every run, good or bad, an investigation written on the run
  itself: what happened. Build these while going through the things, and use them.
- **Long work at night is fine when they say so** (2026-11-23: "då är det ju bra om du kan jobba under natten").
- **The thumb looks far too long** (2026-11-23, of a tea light: "handen är jättevinklad för att tummen är så
  jävla lång. Här är ju ett tillfälle där vi vill korta tummen"; and they asked what a person's thumb measures).
  This reverses "the long thumb stays" of 18 November: a shorter thumb is wanted. The old project's sums: at 0.8 of
  its length (101 mm) the tips meet with the palm level. Not done yet on 23 November: it is a new version of the hand
  and every grip must be checked again.
- **The motors must be at least as strong as real servos** (2026-11-23: "de måste vara skitkena om de inte kan ta
  300 g"). The simulated hand's numbers came from the old project, not from a servo: set them from the servo they
  mean to use, once they name it.
- **A long round thing is taken from above, like the cucumber, not from the side** (2026-11-23: "avlånga sfärerna
  greppas från sidan, vilket är skitkonstigt"). The sweet potato and the aubergine come from above since then.
- **"Stronger hand first"** (2026-11-22), asked to choose between the kinds that do not need strength and a
  stronger hand. Done as the two weakest motors twice as strong (`robot/hardware/hand/flat/hand.toml` `[motors]`,
  with the sums). They did not name numbers: if they say other ones, change them there and run the check.
- **"It's kind of important the thumb and fingers can pinch properly"** (2026-11-22), and they are open to changing
  the hand for it. The calculation of that day (`docs/lessons.md`, "About changing the hand") found no simple change
  that makes the two faces meet flat; the question of a bigger change waits for them on the "For you" page.
- **A thing may be pushed about 1 cm across the table while the hand draws it in** (2026-11-21: "I would accept
  that"). The limit for "clean" is 12 mm since then (`robot/grip/levels.toml`).
- **When the hand opens, both sides must let go together** (2026-11-20): one side letting go first flicks the thing
  away. Watch the forces while letting go.

- **The tuna can and the bun are taken from above since 2026-11-23** (the assistant's choice in the night, not the
  owner's words: they were set "from the side", where the hand cannot get round a thing that low and wide; the owner
  had said the same of the long round things). Undo in `sim/world/things.toml` if they say otherwise.
- **"How grip works" before the code** (the standing rule): on 2026-11-23 the wide grip and the strings' extra pull
  were built in the night and the page changed afterwards. Told in the report. Keep to the order.

- **Letting go** (2026-11-23): the thing must be laid down, not shoved or flicked. The thumb must be able to stand
  still, also once the thing is gone; neither side may let go before the other. A thing flying far off "is not how
  the test works": it has to be put down.
- **Show the try that fails** (2026-11-23, "jag har frågat dig många gånger nu"): for a thing that fails only
  sometimes, a film of a try that works tells them nothing. The check films a failing try (and one that works
  beside it), and the page says which try it is. Say **why** in the report, per thing, in a sentence.
- **A film that will not load is a fault of the page**: no film where there is nothing to film, and say so.
- **Back to the grid, by any way, returns to where it was scrolled** (asked twice; "← Grip" is a link and went to
  the top until 2026-11-23).

- **The 14 tries stay** (2026-11-23, after thinking aloud about trying each thing once, exactly placed, first): "vi
  låter det vara". 5 mm is not much, and a real hand never comes in exactly right. Why 14: the thing seen exactly
  and 5 mm off in each of six directions (7), each set down in two places (2). If it must go faster, one set-down
  place halves it.
- **The hand should feel its way** (2026-11-23): "kan vi inte göra en del av algoritmen så att den känner sig fram",
  so that a thing standing a little off is found and taken right every time. A direction for grip itself, not for
  the check.
- **A little rolling resistance, not too much** (2026-11-23): "saker rullar ju ändå". Done as 0.01 of a lying
  cylinder's weight (`sim/world/things.toml` `[defaults]`). And a thing that ends within 1 cm of where it was set
  down is fine ("inom 1 cm så är jag nöjd"; 2 cm was mentioned and left): the limit is 10 mm
  (`robot/grip/levels.toml`).

- **"Thin things next"** (2026-11-23, 13:17): after the wide grip, the thin things lying down, before more work on
  feeling its way.
- **A flat thing must stay flat in the hand** (2026-11-24, 03:00, of the table knife that rolls 11 to 16 degrees
  about its own length; they had first read it as turning about the upright, then found the film under cuboid,
  long, lying, very small): "det är inte okej ... vi måste räkna med det värsta ... vi måste ha marginal". A real
  hand would manage, and that is the point: the simulation must not pass what leaves no margin. The roll counts,
  the judging stays as it is.
- **The very small things: pinch with the fingertips themselves** (2026-11-24): "ett nytt sätt att pincha med
  fingertopparna, kanske istället för insidan av ... fingrarna ... vi får prova oss fram tills vi lyckas". This
  answers the question about a new thumb tip: not a new hand, a new way with this one. The ends of the thumb and
  the fingers may press for the lowest things; the inside faces still press for everything else.
- **The chocolate button is set aside, not removed** (2026-11-30): "chocolate button kan vi typ skita i just nu
  men låt den vara kvar. Asså jag kan inte ens plocka upp den med fingrarna". The thing stays in the set and keeps
  its red mark; no more work on it for now. (The chat's reading: the same goes for whatever a person's own
  fingers cannot pick straight off a table; ask before spending a night on such a thing.)
- **A thing too low or too big to take straight off the table: drag it to the edge and take it from below**
  (2026-12-01, after seeing the four ungripped things beside the hand): "många av dem här små objekten måste man
  lyfta genom att dra objektet till kanten av ytan de ligger på (bänken eller bordet) och fånga de underifrån. Det
  är ett helt annat grepp som också kräver att objektet går att dra längs med ytan i en väg som undviker andra
  objekt på bordet. Det borde gå men kanske inte fokus just nu." The book is the same for the opposite reason:
  "man måste greppa den underifrån för att ens nå runt. När jag greppar böcker så flyttar jag dem lite så jag kan
  greppa längs deras kortaste sida." Decided: **a chopstick, a stick of gum and a book get this wholly new grip**
  ("kör vi helt nytt grepp"); no more work on taking them straight off the table. Not the focus now: ask before
  starting it. It needs things the simulation does not have yet: a table with an edge, and other things on it to
  go round.
- **The fingertip skin sinks 1 to 2 mm, not 3** (2026-12-01, pressing their own fingertip): "min hud här på
  fingrarna, den flyttar sig kanske 2 mm max ... 3 mm tycker jag känns lite mycket. Mjuka fingrar har man inte. Det
  är nästan så att vi bara ska köra 1 mm, men ja, 1-2 mm." Done: `sim/physics/physics.toml` `[skin]`. They expect
  sinking in to hold a thing *better*, also against turning ("det borde bara sitta fast mer ... helst runt det
  tunna objektet"): true of a real finger, not of this simulation (`docs/lessons.md`, "About the skin"); say so
  when a thin edge is lost.
- **Finish them, thing by thing** (2026-12-01): "Kan vi inte bara iterera sak för sak tills det funkar? ... vi måste
  nöja oss och bara göra de färdiga, alla objekt." No more side questions: one failing thing at a time until it
  passes every try, then the next.
- **Three categories of thing, and only the first is worked on now** (2026-12-01, evening, after 43 of 50): "so
  really only fix two more grips, then we have actually found the objects that we can grab. The smaller ones we
  have to put into another category that uses a totally different grip. The large ones that we have shrunk down
  will be held with two hands in the future. So that is a third category we will not think about now."
  1. *Taken with one hand straight off the table*: the ways there are. Left to fix: the paper towel roll (made
     smaller) and the phone on its edge ("we could do better").
  2. *Drawn to the table's edge and taken from below*, not built: a chopstick, a stick of gum, a book, and now
     also the table knife, the chocolate button and the grape ("table knife we can grab with the slide to the
     edge method too, same with the chocolate button and the grape"). `later = "edge"` in
     `sim/world/things.toml`; the website shows them apart and does not count them. This also answers the
     question about the knife's wobble: it is not to be cured in the pinch.
  3. *Too big for one hand*: two hands, in the future. The bread loaf and the paper towel roll were made smaller
     so that one hand takes them; nothing else is done about it.
- **After those two, the neural network** (2026-12-01): "after we have fixed paper towel and the standing phone we
  can start the NN training for the gripping and make it better". Ask how they want it begun before starting.
  Asked on 2026-12-02 (all 44 passing): straight away, copying the grip as it is, or after the grip has been made
  simpler? **"Network now."** So the network copies the grip with all its small rules; making the function
  simpler is not a step before it.
- **Use an ordinary training library; do not build one** (2026-12-02, evening, about the first network written out
  with numpy): "installera PyTorch ... ett vanligt ML-bibliotek. Varför har du byggt det själv för? Det är det
  dummaste jag hört." PyTorch is installed in this project's own folder (`.venv`) on their word. Where a standard
  tool exists and only a download stands in the way, ask for the download at once instead of working round it.
- **The network's road, in the owner's order** (2026-12-03, after midnight): first run the function through every
  try and train the network until it does **exactly the same on those tries**; that should not need much data
  ("den ska ju bara göra exakt likadant i de fallen. Eller har jag fel?"), and running many times over each case is
  fine there. Then the size is a thing to **try, not guess** ("flera hidden layers, vi får prova det"): the function
  is complex, "inte som att styra en bil". Think of it as one would of a network that is to draw a sine curve: what
  must it look like to be able to put this function together? Only then a **cost to train against, a soft one**:
  it may do things that are called unacceptable today and be trained slowly better. What the cost is has not been
  decided.
- **Grow the network instead of guessing its size** (2026-12-03, the owner's own idea): begin small (two or three
  layers), train until it no longer gets better, then add a layer that at first only passes the signal on, or
  widen a layer with nodes that at first count for nothing, train again, and go on "tills den blir perfekt". (It
  has a name: Net2Net, growing a network without changing what it answers.) And **every tick the function is
  asked is an example**: none skipped, at the function's own rate.
- **The function is to have no memory** (2026-12-03, noon, on hearing that the network misses where the function
  keeps count): "Funktionen ska ju ha no side effects ... inputs, outputs, och sen inget minne." The same input
  gives the same output; every tick stands by itself, the ticks could be asked in any order, "baklänges" too. And
  not a clock with something laid out along it beforehand either: "Så tycker jag inte vi ska göra." Everything the
  function is told, the network is told. (What was true that day: nothing is kept inside the function, but it hands
  itself a note every tick, with its plan, its step, its clocks and what its closing has felt, and four of its
  steps run on a clock; the network was given almost none of that note. `docs/lessons.md`, "About what the
  function remembers".)
- **The network is asked and answers exactly what the function does, memory and all** (2026-12-03, 12:11,
  told what the function's note is): "Varför spottar inte nätverket ut sådana, och så tränar vi på det? Det vill
  jag lösa ... funktionens output ska exakt vara nätverkets output, även memory-grejer och inputsen med ... allting
  ska vara samma. Det måste vi fixa." So the network is given the function's whole note and writes the next one
  (`robot/grip/twin.py`). This stands beside the wish above that the function should need no memory at all: that
  one is not decided or begun.
- **Near the right tick is right, and every thing done well is paid** (2026-12-03, evening). On the network missing
  the tick where the function changes step: "Det är inte viktigt att den sker precis då. Den behöver ske i
  närliggande tick bara"; to be told "helt fel" for coming a second late teaches a man only to stay away. The
  owner's order of work: copy the function "bara till en viss punkt", a little better than now; then a second
  training where the network has its own notebook and acts in the world, with a cost "väldigt bra formulerad":
  taking the thing and lifting it off the table is good progress, lifting and moving it more, putting it down near
  more; "för varje grej den gör bra, få feedback för det". And: "Vi kan göra om funktionen så att den är lättare
  att träna på"; the network may say which state it is in, and an order of states that cannot be does nothing.
  Extra inputs (squares, sines) the owner thinks will not help: the function is mostly straight lines.
- **A mark for "we managed, untidily"** (2026-12-03, 19:15, looking at the network's Grip page, "väldigt mycket
  rött, men den lyckas ju fortfarande"): "Vi lyfte den och vi la ner den på ungefärlig plats, med någon rimlig
  gräns. Det var helt snett, allting var sådär, men vi klarade det. Kan vi ha en symbol för det." Never getting it
  off the table is the bad one. Built as a level of its own (`robot/grip/levels.toml`); the 30 mm is the chat's guess.
  The same evening, on the teaching of the changes: "det känns bara som du gjorde en snabblösning ... jag tänkte
  bara att det kanske var ett större problem underneath", and an idea: the network says how many ticks are left
  until a change.
- **Five marks, red to green** (2026-12-03, 19:43): one more level, "om den lyckas få den att lyfta från marken",
  and the colours "röd, kanske orange, gul, nästan gröngul, grön": never off the table (red), lifted (orange), done
  untidily (yellow), moved on the table (yellow-green), clean (green). Each has its own shape too.
- **Nothing discrete out of the function** (2026-12-03, 19:43): "funktionen i sig aldrig outputar något diskret.
  Sen kan vi ju ha något test eller någonting efter". Not built: a question in `docs/plan.toml`.
- **The two trainings** (2026-12-03, 19:43): first the network does exactly as the function, the function made easy
  to imitate, until it can at least lift every thing the function could, best finish them all. Then it is trained
  alone on its own score: "Då kan vi glömma den andra funktionen egentligen. Den ska inte vara med i den andra
  sortens träning alls ... den får göra precis vad den vill", judged as it goes and above all at the end, over the
  whole round.
- **A map of every machine** (2026-12-03, 19:43): "exakt, för värde för värde, indelat i kategorier och
  underkategorier, vad varje input är", high level first and then the detail, how big each network is, all outputs,
  and the function as a flow. There will be several networks: each gets its map (the website's "How it is built",
  `web/inside.py`).
- **No rewrite of the function; networks in its place piece by piece** (2026-12-04, morning, after the night of
  leading failed): "Jag vill att funktionen skulle vara stateless, men den är statefull ... Jag vill inte säga att vi
  ska skriva om funktionen, för jag orkar inte att vi ska göra om allt." Their idea instead: "dela in funktionen i
  massa neurala nätverk som återskapar små bitar", each first matched exactly to its piece's inputs and outputs, then
  trained to do better, at least as good every time, and merged slowly into higher and higher abstractions, "som
  viskleken, men vi byter ut mot neurala nätverk långsamt". Maybe a state machine for the steps with a network for
  each. What changes tick by tick can be a box; what is an event, a big decision, must be mapped out and understood
  first. Clocks could go in as input rather than be kept by the network. Not decided: they asked first for a drawing
  of the function as a machine, to see where to begin (the website's "How it is built", "Its steps", "The four
  closings"). The goal stays one network in the end.
- **One AI in the end, and general** (2026-12-04, afternoon): "jag vill att allt ska vara en fucking AI ... det ska
  vara mer generaliserbart." Their sketch: a network that runs every tick and steers the fingers all the time, given
  the state but never changing it ("den uppdaterar inget state, den får bara state"), and something that decides
  what the state is, maybe written by us first; networks that listen all the time and step in when something
  matters, with a weight for how much; and far more training data, made from the rules on things a little bigger and
  smaller than the 44 ("10% större i alla riktningar, 10% mindre"). They know the plan cannot be learnt from 44 things.
- **Explain with words the owner has** (2026-12-03, 19:43: "Vad fan är naught?", "du är ute och flummar"): say
  zero, not nought; say what a plan, a clock, a path is before using the word; give an example with numbers. Never
  "the step's word", "entries", "a path of 16 numbers" without saying what they are.
- **The owner knows how a network works, not how it is trained**: their own networks were bred, by chance and
  inheritance, and once learnt a share price by heart. They asked for a lesson and for things to watch. Explain
  training in those terms (what breeding does, what the backward sweep adds).
- **How the network is to be trained and tested** (same message): "träna på alla de här objekten, för de är ju ganska
  olika. Sen får du prova objekt som ligger någonstans där emellan. Det är ju det som är tanken." Train on all 44;
  test on new things that lie between them (`sim/world/between.toml`). And say plainly, each time: how it was
  trained, how it does on the things it was trained on, and how on things it was not.
- **One status page for each way of gripping, and a way to flip between them** (same message): "nu har vi en ny
  greppfunktion, basically, som är det neurala nätverket, och jag vill att man ska kunna bläddra emellan dem ... Här
  har vi nästan grönt på allt med den gamla metoden. Nu vill jag se: jag bläddrar mellan nya och den gamla ... I
  framtiden kanske vi har flera olika sådana här greppfunktioner." With films for each. The Grip page has a switch.
- **More turns of teaching through the night: yes** (2026-12-02).
- **The bread loaf was just too big** (2026-12-01): "brödet är bara för stort. Den måste vi stryka eller göra
  mindre eller mjukare ... bread loaf gör vi mindre ... redan nu och träna på den tillsammans med de andra
  greppen." A thing in the set that no hand like this could take may be made smaller: it is the set that was
  wrong, not the grip.

## Where it is all going

- **Two problems** (2026-11-03): gripping, and holding the hand steady while it comes in, grabs and holds. Gripping
  first. Precision by phase: a centimetre or two is fine while moving freely; grabbing and putting down need
  millimetres and go slowly.
- **The plan for grip** (2026-11-21, which replaces the 2026-11-20 "rules for each named thing"): one function fed with
  numbers; goal one, grip everything; goal two, make the function simpler; then a neural network is trained to answer
  as the function does, swapped in, and improved in the simulation. Things it was never built for (something between a
  chopstick and a fork) are the test of whether it has understood.
- **After the basic shapes**: things made of several shapes, then odd shapes (maybe with "how far is each finger from
  the surface" as an input). A plate and a frying pan were mentioned. One problem at a time.
- **Later** an LLM or another program chooses where the hand starts and from which direction, and the part that moves
  the arm puts it there. Not now: for now the start is part of a run's set-up.
- **The robot sees a marked-up picture** (2026-11-26, an idea for later, said so that it is written down): "att AI:n
  ser, att den ser med ögonen ... att det blir en overlay, som att koppen ramas in. Allting som är grepp, allting som
  är klickbart, kanske får en färg". The AI that decides does not get the bare camera picture: over it, every thing
  the hand could take is framed and coloured, like a screen where things can be clicked. Asked to fetch a cup, it
  marks the cup, "clicks" it and gets what is known about it. (The chat's reading, not the owner's words: the
  click's answer is where grip's numbers for a thing would come from: shape, measurements, how it rests.)
- **Buying instead of building** (2026-11-26, a thought, not decided): order a finished robot hand from China and
  build only the arm, "eller att jag beställer hela ... robotarmen i sig och gör bara mjukvaran". What can be
  ordered and for how much, as looked up that day, is in `docs/history.md`.
- **Their own recordings** of their hand gripping things are in the old grip project (`videos/`, private, on this
  computer only), with a recorder they use from the phone. Not moved here yet.
