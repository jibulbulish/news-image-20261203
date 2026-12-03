[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/jibulbulish/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/jibulbulish/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# The World in One Day — Thursday 3 December 2026

An entry for the [make.fun bounty "Sum up 3 December's world news in one image"](https://make.fun/bounty/news-image-20261203) ($100).

## What it is

A single 1024x1024 newspaper front page that sums up Thursday 3 December 2026 in **36 stories from 28 places on 5 continents**:

- **Hero story** — the attack on Temple Israel in West Bloomfield, Michigan: a gunman rammed a car into the synagogue while 140 children were inside; security shot him dead, no children or staff were hurt. Drawn scene included.
- **The day at a glance** — Russian strikes kill 25 across Ukraine and damage the German embassy in Kyiv; JFK's new $4.2bn Terminal 6 opens; Kim Jong Un tours Tianjin as his state visit to China wraps up.
- **World map** — 12 numbered places where the news happened, from Michigan to Tokyo.
- **20 more stories** — the Mauritania boat disaster (224 dead), the Senate's second Epstein files bill, Houthi missile debris over Riyadh, Seoul's ex-first lady jailed, Indian state polls, the yen past 161, Nvidia's Jensen Huang before the Senate, the World Chess Championship, and more.
- **In brief** — 12 one-line stories, from Syria aid to the MLB lockout.
- **Hour-by-hour timeline** — the day from the 00:15 Ukraine toll to the evening arrest at Trondheim synagogue.

## How it is made

`main.py` is a stdlib-only Python program. Run it from this directory:

```
python3 main.py
```

It draws everything from scratch — a hand-built 5x7 bitmap font, geometric drawing primitives, and a hand-written PNG encoder — and writes `./output/entry.png` (1024x1024, under 1 MiB). No external fonts, images, or network access at runtime. The output is fully deterministic: two runs produce byte-identical PNGs.

See [BUILD-NOTES.md](BUILD-NOTES.md) for the full story list with the date basis of every story, the layout, and the verification results.
