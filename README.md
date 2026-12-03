# World News in One Image — 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/jibulbulish/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/jibulbulish/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

Entry for the make.fun bounty **"Sum up 3 December's world news in one image"**
(slug `news-image-20261203`, $100 prize pool, entries close Sat 5 Dec 2026 07:00 WIB,
competition opened 2026-12-03T00:00:00Z / Thu 3 Dec 07:00 WIB).

## What it does

`main.py` (Python 3, stdlib only) draws a 1024×1024 news-poster PNG —
"WORLD NEWS — Thursday 3 December 2026" with 7 verified stories — and writes
it to `/output/entry.png`.

## Run

```sh
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # or any path you pass
```

## Why it is safe for the bounty sandbox

- **No network, no clock, no randomness, no system fonts.** The PNG is
  encoded by hand (`zlib` + `struct`) and all text is drawn with an embedded
  5×7 bitmap font, so it runs identically anywhere Python 3 exists.
- **Fully deterministic:** two runs produce byte-identical output
  (verified — see BUILD-NOTES.md).
- **Within limits:** 1024×1024 px, ~22 KB (limit 1 MiB).

## Layout

Dark-navy front page: masthead, one hero story (Trump demands a $1.5 trillion
defence budget, with stat chips "$1.5 TRILLION / $53.6BN DRONES / $58.5BN AI")
beside a world map with numbered markers for all 7 stories, then 6 cards in
a 2×3 grid, each with a topic tag, headline, one-paragraph summary and a
small geometric icon (files, train, gavel, chart, pawn, ballot). Footer
cites the sources.

## License

MIT — see `LICENSE`.
