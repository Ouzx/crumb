# The rise

```tree
From a meal to its peak: how far the dough has come
├── 1. Somebody feeds it .............. http#"POST /feedings", table#feedings
├── 2. Take the readings since then ... the good ones
│   └── From a clock that runs ahead → waits until its time
├── 3. Measure the rise ............... in percent of where the dough started
├── 4. Wait for the peak .............. all there is to say is how far it's up
└── 5. Know it has peaked ............. only looking back
    ├── Hardly risen → no peak, just noise
    ├── Still near the top → no peak yet
    └── Clearly sinking → the top was the peak
```

## Somebody feeds it

The button on the page: `src/crumb/app.py#post_feeding`, `src/crumb/store.py#feed`. Only the last meal counts (`src/crumb/store.py#last_feeding`).

## Take the readings since then

`src/crumb/store.py#load`, then cleaned: [[docs/readings#Throw out what the sensor got wrong|wrong ones out]].

## From a clock that runs ahead

`src/crumb/store.py#scan`, #`query =` · nothing later than now is read.

## Measure the rise

`src/crumb/rise.py#rise_since`. Averaged over five readings. The start is the lowest the dough stood in its first half hour of readings, as some press the button before they pour.

## Wait for the peak

`src/crumb/verdict.py#wait`. It says how far the dough is up, and for how long it has been at it.

## Know it has peaked

`src/crumb/rise.py#find_peak`. A top is only a top once the dough has come down from it.

## Hardly risen

#`if top["rise"] < REAL_RISE:` · under 40%.

## Still near the top

#`if risen["rise"][-1] > top["rise"] - FALLEN:` · less than 3 points below it, which the sensor alone can do.

## Clearly sinking

#`return Peak(`
