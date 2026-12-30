"""The page: the verdict, and the jar with the curve that led to it."""

from datetime import datetime
from html import escape
from pathlib import Path

import pandas as pd

from crumb.readings import JAR_MM
from crumb.rise import Peak
from crumb.verdict import Verdict

CSS = (Path(__file__).parent / "page.css").read_text()
JAR_X, JAR_WIDTH = 440, 110
BUBBLES = [
    (18, 14, 5),
    (46, 30, 8),
    (82, 18, 6),
    (66, 46, 4),
    (28, 44, 6),
    (92, 38, 4),
    (52, 70, 6),
    (86, 82, 5),
    (22, 92, 7),
]


def render(name: str, verdict: Verdict, risen: pd.DataFrame, now: datetime) -> str:
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<meta http-equiv="refresh" content="300">
<title>{escape(verdict.headline)}</title>
<style>{CSS}</style>
<main class="{verdict.state}">
<h1>{escape(verdict.headline)}</h1>
<p>{escape(verdict.detail)}</p>
{draw_jar(risen, now, verdict.expected) if len(risen) else ""}
<form method="post" action="/feedings"><button>I fed {escape(name)}</button></form>
</main>
</html>
"""


def draw_jar(risen: pd.DataFrame, now: datetime, expected: Peak | None) -> str:
    """The curve runs into the jar at the height the dough has now, a millimetre a pixel."""
    times, heights = list(risen["at"]), list(risen["height_mm"])
    wide = (now - times[0]).total_seconds() or 1
    points = " ".join(
        f"{(at - times[0]).total_seconds() / wide * JAR_X:.1f},{JAR_MM - height:.1f}"
        for at, height in zip(times, heights, strict=True)
    )
    dough, start = heights[-1], heights[0]
    bubbles = "".join(
        f'<circle cx="{JAR_X + x}" cy="{JAR_MM - y}" r="{r}"/>'
        for x, y, r in BUBBLES
        if y + r < dough
    )
    band = f'x="{JAR_X - 3}" y="{JAR_MM - start - 2:.1f}" width="{JAR_WIDTH + 6}" height="4"'
    ahead, wait = "", 0.0
    if expected:
        wait = min((expected.at - now).total_seconds() / wide * JAR_X, JAR_X)
        ahead = draw_ahead(wait, dough, start * (1 + expected.rise / 100))
    box = f"-4 -14 {JAR_X + JAR_WIDTH + wait + 12:.0f} 202"
    return f"""<svg viewBox="{box}" role="img" aria-label="The dough since it was fed">
<polyline class="curve" points="{points}"/>
<clipPath id="glass"><rect x="{JAR_X}" width="{JAR_WIDTH}" height="{JAR_MM}" rx="10"/></clipPath>
<g clip-path="url(#glass)">
<rect class="dough" x="{JAR_X}" y="{JAR_MM - dough:.1f}" width="{JAR_WIDTH}" height="{dough:.1f}"/>
<g class="bubbles">{bubbles}</g>
</g>
<rect class="glass" x="{JAR_X}" y="0" width="{JAR_WIDTH}" height="{JAR_MM:.0f}" rx="10"/>
<rect class="lid" x="{JAR_X - 4}" y="-12" width="{JAR_WIDTH + 8}" height="12" rx="3"/>
{ahead}
<rect class="band" {band} rx="2"/>
</svg>"""


def draw_ahead(wait: float, dough: float, top: float) -> str:
    """Dashes from the jar to the peak that's expected, level when they get there."""
    x, up = JAR_X + JAR_WIDTH, dough - top
    path = f"M{x},{JAR_MM - dough:.1f} q{wait / 2:.1f},{up:.1f} {wait:.1f},{up:.1f}"
    return f"""<path class="ahead" d="{path}"/>
<circle class="peak" cx="{x + wait:.1f}" cy="{JAR_MM - top:.1f}" r="6"/>"""
