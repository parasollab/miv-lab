"""Simulate the stimulation steps of a plan with livn and save each one as a recording session.

    python culture/run_plan.py applications/lab-schedule/plans/plan-39-LZ.json sessions/plan-39-LZ
    python culture/run_plan.py applications/lab-schedule/plans/plan-39-LZ.json sessions/cs4 --culture cs4

A culture is one simulated network. Replacing its cells gives it a new one, and all sessions of the same cells
share a preparation. Media changes, cell moves and the time between the steps are not simulated. The pulses and
the simulated time per step are placeholders.
"""

import argparse
import json
import uuid
from pathlib import Path

from livn.data.rsf import store
from livn.env import Env
from livn.policy import BiphasicPulsePolicy
from livn.system import Monolayer

CELLS = 200
DURATION = 100.0  # ms per stimulation step
PULSES = {"channels": [0], "amplitude_uA": 50.0, "pulse_times": [10.0, 60.0]}


def steps(plan):
    """The steps that matter here as (start, action, incubator, culture, step), in time order."""
    for row in sorted(plan["plan"], key=lambda row: row["start"]):
        action, args = row["action"], row["arguments"]
        if action == "stimulate":
            yield row["start"], action, args[0], args[1], args[2]
        elif action == "replace-cells":
            yield row["start"], action, args[1], args[3], args[4]


def network(name, seed):
    env = Env(Monolayer(total_cells=CELLS, seed=seed), seed=seed).init().apply_model_defaults()
    return env.record_spikes().record_membrane_current(), {"id": uuid.uuid4().hex, "label": name}


def simulate(plan, out, only=None):
    cultures, count = {}, 0
    for seed, (start, action, incubator, name, step) in enumerate(steps(plan)):
        if only and name not in only:
            continue
        if action == "replace-cells" or name not in cultures:
            cultures[name] = network(name, seed)
        if action != "stimulate":
            continue
        env, prep = cultures[name]
        pulses = BiphasicPulsePolicy(n_channels=env.io.num_channels, **PULSES)
        run = env.run(DURATION, stimulus=pulses)
        labels = {"step": step, "planned_start": start, "incubator": incubator}
        store(
            run, out / f"{start:03d}-{name}", env, prep=prep, programs=[{"policy": pulses, "labels": labels}]
        )
        print(f"{start:>4}  {name} in {incubator}: {len(run.spike_times)} spikes", flush=True)
        count += 1
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("plan", type=Path)
    parser.add_argument("out", type=Path, help="a new directory for the sessions")
    parser.add_argument("--culture", action="append", help="only this culture (can be repeated)")
    args = parser.parse_args()
    if args.out.exists() and any(args.out.iterdir()):
        parser.error(f"{args.out} is not empty")
    done = simulate(json.loads(args.plan.read_text(encoding="utf-8")), args.out, args.culture)
    print(f"{done} sessions in {args.out}")
