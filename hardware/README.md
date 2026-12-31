# Hardware

The first MiV automation code, from February to June 2023. It is kept as it was, except for addresses and paths, and has
not been run since.

- [`recording/`](recording/): `recipe.py` starts the [Open Ephys GUI](https://open-ephys.org/gui), loads a signal chain
  from `templates/` through its HTTP API, records and closes it again. Set the address of the recording computer and the
  paths first.
- [`gantry_test/`](gantry_test/): a ROS 2 and Gazebo simulation of a three-axis gantry, with a model exported from
  SolidWorks.

`gantry_test/` is adapted from the ROS 2 package "Chess Manipulator" by Zein Alabedeen Barhoum and Rahaf Alshaowa, which
is under the Apache License 2.0. Its README is still theirs.
