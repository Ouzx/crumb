# Readings

```tree
Legend: ① must read
The lid sends a reading: kept as it came, judged before it counts
├── 1. Take it ................................. http#"POST /readings"
│   └── Not a reading → http#422, and nothing is kept
├── 2. Keep it ................................. table#readings, wrong ones too
│   └── Sent twice → kept once
└── 3. ① Throw out what the sensor got wrong ... before anything is worked out
    ├── Not in the jar ...... the lid is off, or there's dough on the sensor
    ├── Not in a kitchen .... the thermometer is waking up, or came loose
    └── A hand in the jar ... a jump the readings around it don't share
```

## Take it

`src/crumb/app.py#post_reading`. `src/crumb/readings.py#Reading` says what a reading is: a temperature, and the gap from the lid down to the dough. With no time given, it's now.

## Not a reading

Only what isn't a number, or a gap below nothing. A number that can't be true is still let in: the mistakes are worth having when a sensor starts to fail.

## Keep it

`src/crumb/store.py#keep`, in the file env#CRUMB_DB names (`src/crumb/store.py#connect`).

## Sent twice

#`"INSERT OR REPLACE` · a lid that got no answer sends again. The time is the key, so the second one lands on the first.

## Throw out what the sensor got wrong

`src/crumb/clean.py#clean`. Everything after this believes what it's given: one hand in the jar let through reads as a dough that shot up and fell, and that is what a peak looks like.

## Not in the jar

#`in_jar =` · nearer than a millimetre, or further than the jar is deep. With the lid off, the sensor finds nothing and says 8190.

## Not in a kitchen

#`in_kitchen =` · below 0 °C or above 45. The thermometer says 85 before it has measured anything, and -127 with its wire off.

## A hand in the jar

#`around =` · more than 12 mm from the middle value of the 20 minutes on each side. Dough at its quickest needs the best part of an hour for that, so a real rise stays whole.
