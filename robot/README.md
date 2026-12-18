# robot

Everything that would be on a real robot. Nothing in here asks the simulation anything: it learns about the world only
through `senses` and moves only through `hardware`.

- `hardware/`: the hand and the body, and the one way to tell the motors what to do
- `senses/`: what the robot knows about the world and itself
- `bodymap/`: knowing its own shape and reach
- `grip/`: taking things
- `stability/`: holding and moving the hand
