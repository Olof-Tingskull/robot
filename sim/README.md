# sim

Everything that exists only because we simulate, and that reality replaces one day.

- `physics/`: the pretend hand, motors, table and contacts (for now the old grip project's, through `physics/old.py`)
- `world/`: the things the robot handles, by shape and size
- `run.py`, `run.toml`: one run of a thing: the set-up, the outside's part (lifting, carrying), the measuring
- `check.py`: every thing tried 14 times and filmed (once; every try of a thing that fails any) → `data/grip/`
- `beside.py`: a thing with no way of gripping, drawn beside the open hand from four sides → `data/grip/beside/`
- `lift.py`: a thing taken and raised a little, and read: how far it rose and what let go of it (for a thing with no
  way of gripping yet; it can change a number of the grip or of the simulation for that try only)
- `film.py`: a film of a run

The neural network that copies grip (robot/grip/network.py): `examples.py` records every tick of the tries, with grip in
charge or, in a turn of teaching, with the network in charge and grip saying beside it what it would do; `train.py`
trains it on everything recorded; `trynet.py` runs the tries with it in grip's place; `teach.py` does whole turns.
`grow.py` (numbers in `grow.toml`, the fitting in `growfit.py`) finds its size by growing it: from two small layers up, each size trained
- `twin.py`, `twinfit.py`: the network that is asked and answers grip's notebook too (`robot/grip/twin.py`): grip asked again every recorded moment without the simulation (`notes`), the notebook laid out as a row and the tables (`tables`), the fitting (`fit [first | second]`), how close it copies and how many of the notebook's choices are right (`off`), all tries with it in grip's place (`try`).
until it gets no better, then made wider or deeper without changing an answer → `data/grip/network/grow/`.
