# Lab exchange

<p align="center">
  <img src="../../docs/lab-exchange.gif" width="480" alt="Two gantries take the lids off the containers and swap the cultures inside, while two arms carry cultures to and from the racks">
</p>

Two gantries take the lids off four containers and take the old cultures out. One arm carries those to the racks and
the other brings new ones. No robot can do an exchange alone, so every culture changes hands on the way.
[Lazy-DaSH](https://github.com/parasollab/lazy-dash) decides which robot does what and plans motions without collisions.

The plan in the picture (shown at 4x) is
[`plans/lab-exchange-4containers-1transfer-deep.json`](plans/lab-exchange-4containers-1transfer-deep.json). It takes
63 s to execute and took 31 s to find. One culture also moves to a container of the other gantry.

## Replay the plan

From the top folder of this repository:

```bash
git submodule update --init planners/lazy-dash
mkdir -p planners/lazy-dash/results
cp applications/lab-exchange/plans/*.json planners/lazy-dash/results/
python3 planners/lazy-dash/interface/viewer/serve.py
```

Then open
http://127.0.0.1:8765/interface/viewer/result.html?file=results/lab-exchange-4containers-1transfer-deep.json

## Plan it again

Build Lazy-DaSH as its README says, then run in `planners/lazy-dash`:

```bash
./build/lazydash_solve scenes/extra/lab/lab-exchange-4containers-1transfer-deep.json --stride 8 --out results/my-plan.json
```

A new run can find a different plan. The scene with two containers, `lab-exchange-2containers.json`, takes about a
second.
