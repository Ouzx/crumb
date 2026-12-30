# The answer

```tree
Somebody looks at the jar: one question, one answer
├── 1. Read the jar ... http#"GET /", the rise since the last meal
├── 2. Decide ......... the first that fits
│   ├── Never fed → state#unfed
│   ├── No good reading for half an hour → state#silent
│   ├── Peaked in the last two hours → state#bake
│   ├── Peaked before that, or fed a day ago → state#hungry
│   └── Anything else → state#rising
└── 3. Say it
    ├── To a browser → the page, with the jar drawn
    └── To anything else → two lines of text
```

## Read the jar

`src/crumb/app.py#look`. The starter's name is env#CRUMB_NAME.

## Decide

`src/crumb/verdict.py#decide`. The order matters: a lid that stopped talking comes before anything read from its last words. The answer (`src/crumb/verdict.py#Verdict`) carries the peak that's expected, for the page to draw.

## Never fed

#`if fed_at is None:`

## No good reading for half an hour

#`if now - heard > QUIET:` · six readings missed or thrown out. An old rise would look like a calm starter.

## Peaked in the last two hours

#`if peak and now - peak.at <= BAKE_WINDOW:`

## Peaked before that, or fed a day ago

#`if peak or now - fed_at > A_DAY:` · a starter that never rose is hungry too, or worse.

## Anything else

#`return wait(`

## To a browser

`src/crumb/page.py`, styled by `src/crumb/page.css`. The curve runs into the jar at the height the dough has now, and goes on in dashes to the peak that's expected; the band is where it started. The page asks again every five minutes, as often as the lid does. In a cold kitchen it looks like `docs/cold-kitchen.png`.

## To anything else

`src/crumb/verdict.py#__str__`
