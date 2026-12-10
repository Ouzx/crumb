# Readings

```tree
The lid sends a reading: kept as it came
├── 1. Take it ... http#"POST /readings"
│   └── Not a reading → http#422, and nothing is kept
└── 2. Keep it ... table#readings, wrong ones too
    └── Sent twice → kept once
```

## Take it

`src/crumb/app.py#post_reading`. `src/crumb/readings.py#Reading` says what a reading is: a temperature, and the gap from the lid down to the dough. With no time given, it's now.

## Not a reading

Only what isn't a number, or a gap below nothing. A number that can't be true is still let in: the mistakes are worth having when a sensor starts to fail.

## Keep it

`src/crumb/store.py#keep`, in the file env#CRUMB_DB names (`src/crumb/store.py#connect`).

## Sent twice

#`"INSERT OR REPLACE` · a lid that got no answer sends again. The time is the key, so the second one lands on the first.
