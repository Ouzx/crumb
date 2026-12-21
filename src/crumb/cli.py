"""`crumb serve` for a real jar, `crumb demo` for a made-up one."""

import argparse
import os
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

import uvicorn

from crumb import demo, store


def main() -> None:
    parser = argparse.ArgumentParser(prog="crumb", description="Says when your starter peaks.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("serve", help="keep a real jar's readings, in CRUMB_DB")
    show = commands.add_parser("demo", help="two made-up days, in demo.db")
    show.add_argument("--cold", action="store_true", help="in a cold kitchen, still rising")
    for command in commands.choices.values():
        command.add_argument("--host", default="127.0.0.1", help="0.0.0.0 lets the lid in")
        command.add_argument("--port", type=int, default=8150)
    args = parser.parse_args()

    if args.command == "demo":
        # A file of its own, so a demo never writes over a real jar.
        os.environ["CRUMB_DB"] = "demo.db"
        fill("demo.db", demo.COLD if args.cold else demo.WARM)
    uvicorn.run("crumb.app:app", host=args.host, port=args.port)


def fill(path: str, kitchen: demo.Kitchen) -> None:
    Path(path).unlink(missing_ok=True)
    now = datetime.now(UTC)
    with closing(store.connect(path)) as db:
        store.keep(db, demo.two_days(kitchen, now))
        for meal in demo.feedings(kitchen, now):
            store.feed(db, meal)
