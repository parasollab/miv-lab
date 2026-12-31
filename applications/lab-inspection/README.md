# Lab inspection

<p align="center">
  <img src="../../docs/lab-inspection.gif" width="480" alt="Eight gantries in a 2 x 2 grid of modules take the lids off 32 containers, inspect the specimens and put the lids back">
</p>

Gantries open each container, inspect its specimen and put the lid back. The lab is built from modules with two gantries
and eight containers each, here in a 2 x 2 grid.
[Lazy-DaSH](https://github.com/parasollab/lazy-dash) decides which gantry does what and plans motions without collisions.

The plan in the picture (shown at real speed) is
[`plans/lab-inspection-2x2modules-32containers.json`](plans/lab-inspection-2x2modules-32containers.json). It takes
15 s to execute and took 23 s to find.

## Replay the plan

From the top folder of this repository:

```bash
git submodule update --init planners/lazy-dash
mkdir -p planners/lazy-dash/results
cp applications/lab-inspection/plans/*.json planners/lazy-dash/results/
python3 planners/lazy-dash/interface/viewer/serve.py
```

Then open
http://127.0.0.1:8765/interface/viewer/result.html?file=results/lab-inspection-2x2modules-32containers.json

## Plan it again

Build Lazy-DaSH as its README says, then run in `planners/lazy-dash`:

```bash
PYTHONPATH=interface/python python3 -m lazydash.scenarios lab-inspection --modules 2x2 --containers 8 -o scenes/mine/lab-inspection.json
./build/lazydash_solve scenes/mine/lab-inspection.json --stride 8 --out results/my-plan.json
```

A new run can find a different plan. `scenes/extra/lab/` has smaller labs, and the one with eight containers takes about
three seconds. Beyond about four modules, plan each module separately.
