# Lab schedule

<p align="center">
  <img src="../../docs/lab-schedule-overview.jpg" width="800" alt="3D overview of the lab: a rail with two carriage-mounted arms between four glass incubators on the north side and four on the south side">
</p>

MR-TAPS, a multi-robot task planner, chooses the actions, which manipulator or incubator runs each one and when, so that
all the work finishes as early as possible. The planner is not public yet. The scripts here check and replay its plans
and need only Python.

## The lab

Two manipulators share one rail. M1 serves the four north incubators N1–N4 and M2 the four south ones S1–S4. Each
incubator has a role (r1–r4, one per rail slot). A culture is a batch of cells in one incubator, and each of its steps
needs a role, so cells move forward from incubator to incubator on their own side.

| Action | Done by | Ticks |
|---|---|---|
| move along the rail | manipulator | 1 per slot |
| change media | manipulator | 6 |
| replace cells | manipulator | 8 |
| move cells to the next incubator | manipulator | 8, plus 1 for the slot |
| stimulate | incubator | 5 |

A step can wait for up to three other steps, in its own culture or in others. The actions are in
[`domain.pddl`](domain.pddl) (PDDL 2.1, durative actions).

## The plans

[`plans/`](plans/) holds plans for five random instances of
[`scenarios/scenario.deps.json`](scenarios/scenario.deps.json), each solved with two settings of MR-TAPS (LZ and H) for
60 s on one core. The instances were picked from seeds 1–60 because their longest
chain of waits is close to the busier manipulator's work.

| Seed | Steps | Lower bound | LZ | H |
|---:|---:|---:|---:|---:|
| 9 | 30 | 132 | 149 | 149 |
| 24 | 29 | 115 | 143 | 137 |
| 39 | 31 | 116 | 141 | 137 |
| 41 | 32 | 150 | 225 | 228 |
| 53 | 31 | 136 | 155 | 168 |

A plan file lists timed actions with the manipulators and incubators that each one occupies:

```json
{"solved": true, "makespan": 141, "info": {"planner": "MR-TAPS", "preset": "LZ", ...}, "plan": [
    {"start": 0, "action": "transfer-cells", "arguments": ["m2", "cs1", "s1", "s2", "slot1", "slot2"],
     "robots": ["m2", "s1", "s2"], "duration": 9},
    ...
]}
```

```bash
python check_plan.py scenarios/scenario-39.json plans/plan-39-LZ.json
```

`check_plan.py` confirms that every step runs once, in the right incubator, after the steps it waits for and for the
right time, that carriages and cells are where each action needs them, and that nothing does two things at once.

## Your own scenario

```bash
python make_problem.py scenarios/scenario.tiny.json problem.pddl      # a PDDL problem for domain.pddl
python make_problem.py scenarios/scenario.deps.json --scan 60         # random seeds 1-60 with their lower bounds
```

- `roles` gives one role per rail slot, `ticks` the durations, `start` where the carriages begin.
- A culture starts in incubator `at`. Each step has a `kind` (`media`, `replace` or `stim`) and the `role` it needs.
- `after` lists up to three steps that a step waits for. An index (from 0) names an earlier step of the same culture,
  and `"cs1.2"` names step 2 (from 1) of any culture. The waits may not form a cycle.
- Without `cultures`, `random` builds a seeded test instance.

## The page

<p align="center">
  <img src="../../docs/lab-schedule-page.png" width="800" alt="Top view of the lab above a schedule chart with one row per manipulator and incubator, and arrows for the waits between steps">
</p>

[`viewer/page.html`](viewer/page.html) replays all ten plans in 3D and from above, over a schedule with arrows for
the waits. The motions in the 3D view are illustrative: the plan fixes only when each action runs, and the two carriages
may pass each other. The 3D view loads three.js from jsDelivr. To make a page for a plan of your own:

```bash
python viewer/animate.py scenario.json plan.json page.html
```

<p align="center">
  <img src="../../docs/lab-schedule-close.gif" width="800" alt="3D replay: a manipulator carries a culture plate from one incubator to the next and changes its media">
</p>

Deadlines and time windows are not modelled.
