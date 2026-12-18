"""The page: the verdict, and the jar with the curve that led to it."""

from datetime import datetime
from html import escape
from pathlib import Path

import pandas as pd

from crumb.readings import JAR_MM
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
{draw_jar(risen, now) if len(risen) else ""}
<form method="post" action="/feedings"><button>I fed {escape(name)}</button></form>
</main>
</html>
"""


def draw_jar(risen: pd.DataFrame, now: datetime) -> str:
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
    return f"""<svg viewBox="-4 -14 560 202" role="img" aria-label="The dough since it was fed">
<polyline class="curve" points="{points}"/>
<clipPath id="glass"><rect x="{JAR_X}" width="{JAR_WIDTH}" height="{JAR_MM}" rx="10"/></clipPath>
<g clip-path="url(#glass)">
<rect class="dough" x="{JAR_X}" y="{JAR_MM - dough:.1f}" width="{JAR_WIDTH}" height="{dough:.1f}"/>
<g class="bubbles">{bubbles}</g>
</g>
<rect class="glass" x="{JAR_X}" y="0" width="{JAR_WIDTH}" height="{JAR_MM:.0f}" rx="10"/>
<rect class="lid" x="{JAR_X - 4}" y="-12" width="{JAR_WIDTH + 8}" height="12" rx="3"/>
<rect class="band" {band} rx="2"/>
</svg>"""
