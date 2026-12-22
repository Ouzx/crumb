# The demo

```tree
crumb demo: a made-up jar, so there's something to look at
├── 1. Start a file of its own ... demo.db, never the real jar's
├── 2. Make up two days .......... three meals, a reading every five minutes
│   ├── Warm kitchen ... it has just peaked
│   └── Cold kitchen ... still rising, hours to go
├── 3. Get some of it wrong ...... a hand, a lid off, a cold start
└── 4. Serve it .................. as a real jar would be
```

## Start a file of its own

`src/crumb/cli.py#fill`. The last demo's file is deleted first.

## Make up two days

`src/crumb/demo.py#two_days`, along the curve in `src/crumb/demo.py#risen`. The dice are seeded: the same jar each time.

## Warm kitchen

`src/crumb/demo.py#WARM`

## Cold kitchen

`src/crumb/demo.py#COLD`, with `--cold`.

## Get some of it wrong

`src/crumb/demo.py#with_mistakes`. They go in as any reading does, so the demo shows them being [[docs/readings#Throw out what the sensor got wrong|thrown out]].

## Serve it

`src/crumb/cli.py#main`
