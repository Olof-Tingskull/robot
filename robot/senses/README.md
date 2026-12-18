# senses

What the robot knows about the world and itself (`senses.py`): where the wrist is, what the fingers feel, where the thing
is seen, whether it touches the table. Everything in `robot/` asks here and nowhere else.

Today the senses read the simulation directly. Later they read a camera and real sensors, and the code that asks does not
change. A sense can be made wrong on purpose here: the check sees the thing 5 mm from where it is.
