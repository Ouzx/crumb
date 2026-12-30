# The rise

```tree
From a meal to its peak: how far the dough has come
├── 1. Somebody feeds it .............. http#"POST /feedings", table#feedings
├── 2. Take the readings since then ... the good ones
│   └── From a clock that runs ahead → waits until its time
├── 3. Measure the rise ............... in percent of where the dough started
├── 4. Predict the peak ............... from how far it's up, and how fast
│   ├── Too few readings → too soon to say
│   ├── Stalled → stuck, find it a warmer spot
│   ├── Cold kitchen → no guess before seven hours
│   └── Warm kitchen → a guess after four hours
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

#`query = "SELECT at, celsius` · nothing later than now is read.

## Measure the rise

`src/crumb/rise.py#rise_since`. Averaged over five readings. The start is the lowest the dough stood in its first half hour of readings, as some press the button before they pour.

## Predict the peak

`src/crumb/verdict.py#wait`. It says how far the dough is up, and for how long it has been at it; `src/crumb/forecast.py#predict` adds when it peaks.

## Too few readings

#`if len(risen) < ENOUGH:` · under 30 of them, two and a half hours, there's no shape to go by.

## Stalled

#`if lately.iloc[-1] < REAL_RISE` · up less than 40%, and less than 2 points of it in the last 90 minutes. Higher up, a flat dough is at its top.

## Cold kitchen

#`if risen["celsius"].mean() < COLD_KITCHEN:` · under 20 °C on average since the meal. Cold dough bends late, and an early guess can be hours off.

## Warm kitchen

#`return top_of(risen, trust_after=timedelta(hours=4))` · dough rises slow, fast, slow, and so does a cubic: `src/crumb/forecast.py#top_of` fits one and takes its top. It leaves out the time the dough slept before it moved.

## Know it has peaked

`src/crumb/rise.py#find_peak`. A top is only a top once the dough has come down from it.

## Hardly risen

#`if top["rise"] < REAL_RISE:` · under 40%.

## Still near the top

#`if risen["rise"].iloc[-1] > top["rise"] - FALLEN:` · less than 3 points below it, which the sensor alone can do.

## Clearly sinking

#`return Peak(`
