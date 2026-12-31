"""Checks that every recorded plan and page is right, without a planner."""

import json
import re
import subprocess
import sys
from collections import defaultdict
from itertools import pairwise
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCHEDULE = ROOT / "applications" / "lab-schedule"
sys.path[:0] = [str(SCHEDULE), str(ROOT / "culture")]

import check_plan  # noqa: E402
import make_problem  # noqa: E402


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def names(paths):
    return {"argvalues": sorted(paths), "ids": lambda path: path.stem}


@pytest.mark.parametrize("path", **names((SCHEDULE / "plans").glob("*.json")))
def test_schedule(path):
    seed = path.stem.split("-")[1]
    problems, bounds = check_plan.check(read(SCHEDULE / "scenarios" / f"scenario-{seed}.json"), read(path))
    assert not problems
    assert read(path)["makespan"] >= bounds["lower"]


def test_a_broken_schedule_is_found():
    plan = read(SCHEDULE / "plans" / "plan-39-LZ.json")
    plan["plan"][-1]["start"] -= 20
    assert check_plan.check(read(SCHEDULE / "scenarios" / "scenario-39.json"), plan)[0]


@pytest.mark.parametrize("path", **names((SCHEDULE / "scenarios").glob("*.json")))
def test_scenario_becomes_a_problem(path):
    assert "(define (problem" in make_problem.build(read(path))


def test_page_shows_the_recorded_plans(tmp_path):
    pairs = [
        SCHEDULE / folder / f"{name}.json"
        for seed in (9, 24, 39, 41, 53)
        for preset in ("LZ", "H")
        for folder, name in (("scenarios", f"scenario-{seed}"), ("plans", f"plan-{seed}-{preset}"))
    ]
    page = tmp_path / "page.html"
    subprocess.run(
        [sys.executable, SCHEDULE / "viewer" / "animate.py", "--many", page, "6", *pairs], check=True
    )
    assert page.read_text(encoding="utf-8") == (SCHEDULE / "viewer" / "page.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("path", **names((ROOT / "applications").glob("lab-[ei]*/plans/*.json")))
def test_motion_plan(path):
    plan = read(path)
    assert plan["success"]
    arms = [robot for robot in plan["robots"] if "joint_names" in robot]
    assert len({len(arm["path"]) for arm in arms}) == 1
    actions = defaultdict(list)
    for row in plan["lazydash"]["timeline"]:
        actions[row["robot"]].append((row["start"], row["end"]))
    assert set(actions) == set(range(len(arms)))
    for spans in actions.values():
        assert all(before[1] <= after[0] for before, after in pairwise(sorted(spans)))


def test_culture_runs_the_first_stimulation(tmp_path):
    rsf = pytest.importorskip("livn.data.rsf")
    import run_plan

    plan = read(SCHEDULE / "plans" / "plan-39-LZ.json")
    first = next(row for row in plan["plan"] if row["action"] == "stimulate")
    assert run_plan.simulate({"plan": [first]}, tmp_path) == 1
    recording = rsf.load(next(tmp_path.iterdir())).recording
    assert recording.labels(0)["step"] == first["arguments"][2]
    assert recording.check_delivered(0)["ok"]


@pytest.mark.parametrize(
    "path",
    [*ROOT.glob("*.md"), *ROOT.glob("applications/*/*.md"), *ROOT.glob("hardware/*.md")],
    ids=lambda path: path.parent.name,
)
def test_links(path):
    links = re.findall(r'(?:\]\(|src="|href=")([^)"#]+)', path.read_text(encoding="utf-8"))
    assert [link for link in links if "://" not in link and not (path.parent / link).exists()] == []
