# world

The things the robot handles.

- `things.toml`: the designed set, 50 things: one or two of every kind and size, spread out in their measurements. A name
  is a label for people; nothing in `robot/` looks at it. Each has the direction the hand comes from in its run.
- `groups.toml`, `groups.py`: the owner's sorting, from a thing's measurements alone: one of three basic shapes (cylinder,
  cuboid, sphere), its proportions (flat or thin, long, proportional), the way it rests (standing or lying, where that
  makes a difference), and a size.
