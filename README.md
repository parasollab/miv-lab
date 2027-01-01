# miv-lab

Planning for automated wet labs with [Mind in Vitro](https://mindinvitro.org/) cultures: which robot or incubator does
what and when, how the arms move, and how the cultures respond.

| [Lab schedule](applications/lab-schedule/) | [Lab exchange](applications/lab-exchange/) | [Lab inspection](applications/lab-inspection/) |
|:---:|:---:|:---:|
| <a href="applications/lab-schedule/"><img src="docs/lab-schedule.gif" height="160" alt="Two manipulators on a rail serve eight incubators"></a> | <a href="applications/lab-exchange/"><img src="docs/lab-exchange.gif" height="160" alt="Two gantries and two arms swap the cultures in four containers"></a> | <a href="applications/lab-inspection/"><img src="docs/lab-inspection.gif" height="160" alt="Eight gantries open 32 containers, inspect them and put the lids back"></a> |
| Two manipulators and eight incubators work through the steps of eight cultures | Two gantries and two arms swap the cultures in four containers | Eight gantries open, inspect and close 32 containers |
| MR-TAPS | [Lazy-DaSH](https://github.com/parasollab/lazy-dash) | [Lazy-DaSH](https://github.com/parasollab/lazy-dash) |

The scenarios are test data with placeholder durations and pulses, not lab protocols.

## From a plan to a culture

The stimulation steps of a schedule run in [livn](https://github.com/livn-org/livn), a simulator of in vitro neural
networks. Each one is saved as a livn recording session with its step, incubator and planned start.

<p align="center">
  <img src="docs/culture.svg" width="860" alt="Above, culture cs4 moves through incubators S2, S3 and S4 and is stimulated four times, with new cells before the last time. Below, the simulated spikes of each stimulation.">
</p>

## Try it

Every application comes with recorded plans, so nothing here needs a planner.

```bash
# the schedules in 3D: open applications/lab-schedule/viewer/page.html in a browser

pip install -r culture/requirements.txt
plan=applications/lab-schedule/plans/plan-39-LZ.json
python culture/run_plan.py $plan sessions/cs4 --culture cs4     # simulate one culture of a plan
python culture/plot.py $plan sessions/cs4 cs4 cs4.svg           # draw the figure above

pip install pytest && pytest                                    # check every recorded plan
```

## How it fits together

```mermaid
flowchart LR
    S["<b>Schedule</b><br/>MR-TAPS"] -- "stimulate" --> C["<b>Culture</b><br/>livn"]
    S -. "replace cells" .-> M["<b>Arm motion</b><br/>Lazy-DaSH"]
    M -. "motion time" .-> S
```

The solid arrow works today. The dotted ones need an application that uses both planners on one lab, which is the next
step.

```
applications/     one folder per application, each with its README, inputs and recorded plans
culture/          turns the stimulation steps of a plan into livn simulations
planners/         links to the planners at fixed versions
hardware/         recording control and a gantry simulation from 2023, where the project started
tests/            checks every recorded plan
docs/             pictures
```

To add an application, add a folder to `applications/` that explains itself and holds recorded plans. It doesn't use
files of other applications. Code that a second application needs moves to a folder of its own, like `culture/`.
MR-TAPS is not public yet. It will be linked in `planners/` when it is.

## Relation to livn

miv-lab is a separate project that uses the released livn package. The part that could be useful in livn itself is kept
on the [`miv-automation`](https://github.com/parasollab/livn/tree/miv-automation) branch of our livn fork, and we plan to offer
it to livn later. So far it holds an example that simulates the stimulation steps of a lab plan, with its documentation
page.

## License

[MIT](LICENSE). The pictures of Lab exchange and Lab inspection come from
[Lazy-DaSH](https://github.com/parasollab/lazy-dash), which is under the BSD 3-Clause license. `hardware/gantry_test/` is
adapted from a package under the Apache License 2.0, see [`hardware/`](hardware/).
