# makefun-news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/xiaomaimm667-dot/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/xiaomaimm667-dot/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# The World in One Page — 3 December 2026

Entry for the make.fun bounty **"Sum up 3 December's world news in one image"**
($100, 50 winners; deadline 2026-12-05 08:00).

## What it is

A single deterministic Python program (`main.py`) that draws a
1024×1024 newspaper-style summary of the day's world news — masthead,
six news tiles (Kim in Beijing, UN on Lebanon, Kyiv under fire,
Epstein files, Nvidia on the Hill, Buffett aged 96), an "Also today"
strip (Spain, India), and a sources footer — and writes it as a PNG.

## Run it

```sh
python3 main.py
```

Output: `/output/entry.png` (created if possible), otherwise
`./output/entry.png`.

## Rules compliance

- **Standard library only** — `zlib`, `struct`, `os`, `pathlib`. No
  Pillow, no network access, no external files, no font files.
- **Deterministic** — no timestamps, no randomness, no dict-order
  dependence; the PNG encoder uses a fixed zlib level. Running
  `python3 main.py` twice in a clean directory produces a
  byte-identical file (verified: same SHA-256 on repeated runs).
- **PNG** — hand-encoded (IHDR/IDAT/IEND, RGB, 8-bit, filter 0),
  1024×1024, ~19–20 KB, well under the 1 MiB limit.
- **Text** — drawn with a hand-coded 5×7 bitmap font built into
  `main.py`; all copy is set in capitals so every character is covered.
- Licence: MIT (see `LICENSE`).

## Verified

- Dimensions: 1024×1024
- Size: 19,789 bytes (under 1 MiB)
- SHA-256 of `entry.png`:
  `65b1bbdd72c31566eeac75d839186fa9eef88c20ba36bfc5844256024003fb61`
- Determinism: two runs in separate clean directories produced
  byte-identical output (`cmp` clean)
- Legibility: rendered preview checked — masthead, all six headlines,
  all six summaries in full, "Also today" strip and sources footer
  are legible at full size; headlines and masthead remain readable
  when scaled to 300 px wide.

## Notes / compromises

- All copy is in capitals (bitmap-font limitation) — a deliberate
  newspaper-style choice, not a content change.
- The Kyiv figure ("at least 24 people") is phrased as reported
  ("officials say"); no quotes or figures were invented.
- The summary font is small by design (scale 3, ~21 px glyph height)
  so six full one-line summaries fit; at 300 px wide the body text
  is small but the headlines, date and tile structure carry the page.

---

Entered on [make.fun](https://make.fun/?ref=eager-puffin-56-5735&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards
