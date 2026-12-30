# crumb

> A sample project made for the demos of [treefy](https://github.com/Ouzx/treefy), its history and its pull requests included.

Your sourdough starter has a sensor in its lid. crumb reads it, and says when to feed the starter and when to bake.

```
$ curl localhost:8150
Doris peaked 20 minutes ago. Bake now.
It rose 109% and has just begun to sink.
```

In a browser the same address draws the jar, with a rubber band where the dough started.

![A jar in a cold kitchen, with dashes to the peak three hours away](docs/cold-kitchen.png)

## Run it

You need [uv](https://docs.astral.sh/uv/), and no jar:

```sh
uv run crumb demo         # two made-up days, then http://localhost:8150
uv run crumb demo --cold  # the same in a cold kitchen, the dough still rising
```

With a jar:

```sh
CRUMB_NAME=Doris uv run crumb serve --host 0.0.0.0
```

The lid holds a thermometer and a distance sensor, and posts what they say every five minutes. `gap_mm` is from the lid down to the dough, in a jar 180 mm deep (`JAR_MM`).

```sh
curl localhost:8150/readings --json '{"celsius": 23.5, "gap_mm": 121}'
```

Press "I fed Doris" after each meal, or `curl -X POST localhost:8150/feedings`. The readings live in `crumb.db`, or where `CRUMB_DB` says. There is no login: keep it on your own network. Anyone on it can tell crumb that Doris has eaten.

## How it works

[docs/index.md](docs/index.md) is the way in: the flows as trees, each step naming its code.

MIT licensed.
