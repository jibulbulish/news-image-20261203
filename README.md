[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/jibulbulish/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/jibulbulish/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# World News — Thursday 3 December 2026

One image that sums up the world news of 3 December 2026: a newspaper
front page with a hero story, a world map with seven numbered markers, and
six story cards, each with its own geometric icon.

## What main.py does

`main.py` draws the whole page itself, pixel by pixel, and writes a
1024x1024 PNG. It contains:

- a hand-made 5x7 bitmap font (capitals, digits, basic punctuation),
- a small canvas library: rectangles, lines, circles, triangles, polygons,
  wrapped paragraphs,
- a rough world map drawn from hand-traced continent outlines, with one
  numbered marker per story,
- a hand-written PNG encoder (IHDR, IDAT, IEND chunks with CRC32).

It uses only the Python 3 standard library (`zlib`, `struct`, `math`, `os`,
`sys`). No network, no clock, no randomness, no system fonts.

## How to run

```sh
python3 main.py
```

That writes the image to `/output/entry.png`. To write somewhere else,
pass a path:

```sh
python3 main.py /tmp/my-image.png
```

## Why it is deterministic

Every pixel comes from fixed constants in this one file. Nothing reads the
time, the network, or any random source, and the PNG encoder always uses
the same compression level. Run it twice and the two files are
byte-identical (same SHA-256).

## Size limit

The output PNG must be 1024x1024 and no larger than 1 MiB. It is a flat
newspaper page with large areas of solid colour, so it compresses far
below that limit.

## Stories in the image

1. Attack on Temple Israel synagogue, Michigan, USA (hero)
2. JFK Terminal 6 opens, New York, USA
3. Nidal Hasan firing squad set for today, Texas, USA
4. Strikes kill 25 in Kyiv, German embassy damaged, Ukraine
5. Migrant boat toll climbs to 224, Mauritania
6. India votes on an 850-seat parliament, New Delhi
7. 122 bodies found in a funeral fraud probe, Cape Town, South Africa
