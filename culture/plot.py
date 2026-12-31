"""Draw one culture's way through a plan above its simulated responses, as an SVG.

    python culture/plot.py plan.json sessions/cs4 cs4 cs4.svg

The sessions are those that run_plan.py saved for this culture and plan.
"""

import json
import sys
from pathlib import Path

import numpy as np
from livn.data.rsf import load

WIDTH, LEFT, RIGHT = 900, 64, 20
ROW, TOP = 36, 84  # height of an incubator's row, and where the first one starts
RASTER = 130  # height of a response
INK, SOFT, GRID, OTHER = "#191919", "#666666", "#e3e3e3", "#b9bcc2"
STIMULATE, REPLACE = "#257de0", "#f47230"
KIND = {
    "stimulate": ("stimulate", STIMULATE),
    "replace-cells": ("new cells", REPLACE),
    "change-media": ("media", OTHER),
    "transfer-cells": ("move", OTHER),
}


def text(x, y, content, size=12, color=INK, anchor="middle", weight=400):
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}" '
        f'font-weight="{weight}">{content}</text>'
    )


def line(x1, y1, x2, y2, color=GRID, width=1.0, extra=""):
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" '
        f'stroke-width="{width}" {extra}/>'
    )


def steps(plan, culture):
    """The culture's actions as (start, end, action, incubator, incubator afterwards)."""
    for row in sorted(plan["plan"], key=lambda row: row["start"]):
        action, args = row["action"], row["arguments"]
        end = row["start"] + row["duration"]
        if action == "stimulate" and args[1] == culture:
            yield row["start"], end, action, args[0], args[0]
        elif action in ("change-media", "replace-cells") and args[3] == culture:
            yield row["start"], end, action, args[1], args[1]
        elif action == "transfer-cells" and args[1] == culture:
            yield row["start"], end, action, args[2], args[3]


def draw(plan, sessions, culture):
    actions = list(steps(plan, culture))
    places = sorted({place for *_, here, there in actions for place in (here, there)})
    span = max(end for _, end, *_ in actions)
    inner = WIDTH - LEFT - RIGHT

    def x(t):
        return LEFT + inner * t / span

    def y(place):
        return TOP + ROW * (places.index(place) + 0.5)

    out = [
        text(LEFT, 24, f"Culture {culture} in the plan, and its simulated responses", 15, INK, "start", 600),
        text(
            LEFT,
            43,
            "Above, plan time in ticks. Below, each stimulation as simulated by livn.",
            12,
            SOFT,
            "start",
        ),
    ]
    bottom = TOP + ROW * len(places)
    for place in places:
        out.append(text(LEFT - 12, y(place) + 4, place.upper(), 12, SOFT, "end"))
        out.append(line(LEFT, y(place), WIDTH - RIGHT, y(place)))
    out.extend(text(x(tick), TOP - 8, tick, 11, SOFT) for tick in range(0, span + 1, 10))

    responses = []
    for start, end, action, here, there in actions:
        name, color = KIND[action]
        if action == "transfer-cells":
            out.append(line(x(start) + 1, y(here), x(end) - 1, y(there), color, 5, 'stroke-linecap="round"'))
            out.append(text(x((start + end) / 2) + 6, (y(here) + y(there)) / 2 - 6, name, 11, INK, "start"))
            continue
        out.append(
            f'<rect x="{x(start) + 1:.1f}" y="{y(here) - 8:.1f}" width="{x(end) - x(start) - 2:.1f}" height="16" '
            f'rx="4" fill="{color}"/>'
        )
        out.append(text(x((start + end) / 2), y(here) - 13, name, 11, INK))
        if action == "stimulate":
            responses.append((x((start + end) / 2), y(here) + 8, start, here))

    gap, first = 22, bottom + 54
    wide = (inner - gap * (len(responses) - 1)) / len(responses)
    cells = None
    for i, (from_x, from_y, start, here) in enumerate(responses):
        session = load(sessions / f"{start:03d}-{culture}")
        run, recording = session.run, session.recording
        left = LEFT + i * (wide + gap)
        middle = left + wide / 2
        size = len(session.simulation["sources"]["ids"])
        out.append(
            f'<path d="M{from_x:.1f},{from_y:.1f} V{bottom + 4:.1f} L{middle:.1f},{first - 24:.1f}" fill="none" '
            f'stroke="{STIMULATE}" stroke-width="1.5" opacity="0.45"/>'
        )
        fresh = cells is not None and recording.prep["id"] != cells
        cells = recording.prep["id"]
        out.append(text(left, first - 8, f"at {start} in {here.upper()}", 12, INK, "start", 600))
        if fresh:
            out.append(
                f'<rect x="{left + wide - 68:.1f}" y="{first - 17:.1f}" width="9" height="9" rx="2" fill="{REPLACE}"/>'
            )
            out.append(text(left + wide, first - 8, "new cells", 12, INK, "end"))
        out.append(
            f'<rect x="{left:.1f}" y="{first}" width="{wide:.1f}" height="{RASTER}" fill="none" stroke="{GRID}"/>'
        )
        for edge in sorted({round(float(t)) for t in np.asarray(recording.planned(0).time)}):
            at = left + wide * edge / run.duration
            out.append(line(at, first, at, first + RASTER, SOFT, 1.5, 'stroke-dasharray="6 4"'))
        for cell, t in zip(np.asarray(run.spike_ids), np.asarray(run.spike_times), strict=True):
            at, level = left + wide * t / run.duration, first + RASTER * (1 - (cell + 0.5) / size)
            out.append(line(at, level - 3.5, at, level + 3.5, STIMULATE, 2, 'stroke-linecap="round"'))
        for ms in (0, run.duration / 2, run.duration):
            anchor = "start" if ms == 0 else "end" if ms == run.duration else "middle"
            out.append(
                text(left + wide * ms / run.duration, first + RASTER + 15, f"{ms:.0f}", 11, SOFT, anchor)
            )
    low = first + RASTER
    out.append(
        f'<text transform="translate({LEFT - 14},{first + RASTER / 2:.0f}) rotate(-90)" font-size="12" fill="{SOFT}" '
        f'text-anchor="middle">cells</text>'
    )
    out.append(
        text(
            LEFT,
            low + 36,
            "Each mark is a spike, at its time in ms. The dashed lines are the pulses.",
            12,
            SOFT,
            "start",
        )
    )
    height = low + 50
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" '
        f'font-family="Segoe UI, Helvetica, Arial, sans-serif" role="img">\n'
        f"<title>Culture {culture}: its steps in the plan and its simulated responses</title>\n"
        f'<rect width="{WIDTH}" height="{height}" rx="8" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n"
    )


if __name__ == "__main__":
    plan_file, sessions, culture, out = sys.argv[1:]
    plan = json.loads(Path(plan_file).read_text(encoding="utf-8"))
    Path(out).write_text(draw(plan, Path(sessions), culture), encoding="utf-8", newline="\n")
