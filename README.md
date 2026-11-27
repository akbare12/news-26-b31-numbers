# The World in One Page — 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b31-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b31-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up world news on **Thursday 26 November 2026** — **50 stories**
in a single 1024×1024 page for the [news-image-20261126](https://make.fun/bounty/news-image-20261126)
bounty on [make.fun](https://make.fun).

## Layout (V29)

- **Masthead + DATE CHECK** — every story happened or moved on Thu 26 Nov 2026;
  items dated 25 Nov are tagged `[CL]` and never lead.
- **Top strip — 10 cards, 5×2**: Gaza, Kyiv, Bogor (13 dead / 13 missing),
  Jerusalem, Pyongyang, Washington, London, Moscow, Bangkok, Cologne.
- **Middle left — 3 heroes stacked vertically**: (1) Macy's 100th Thanksgiving
  Parade postponed — first time ever for weather; (2) IRGC claims mines hit
  two tankers in Hormuz, one a supertanker carrying 2M barrels; (3) Trump
  tariff salvo sparks a market rebound. Each hero carries a headline, a deck,
  a full WHY IT MATTERS, and a stat bar.
- **Middle right — tall world map** with 12 numbered pins and a map key.
- **Bottom — ALSO TODAY, 37 more stories** in 3 columns, then a 26 Nov
  timeline strip and a sources footer. (V29 differs from V11 and V17:
  the heroes are stacked vertically on the left beside a tall map,
  instead of running horizontally under the cards.)

Tags: `[C]` confirmed 26 Nov · `[R]` reported · `[CL]` claimed or 25 Nov context.

## How it is built

- `gen.py` renders `entry.png` at build time with Pillow (1024×1024).
- `main.py` is **stdlib-only** (`os` / `shutil`): it copies the pre-rendered
  `entry.png` into `$MAKEFUN_OUTPUT_DIR/entry.png`. It never imports PIL
  or numpy, so it runs on the stdlib-only grader.
- All text is measured with real font metrics against its real column width;
  nothing is truncated with ellipses.

## Verification

- `entry.png`: 1024×1024, 192250 bytes
- SHA-256: `14341cdcd857d37dc1b1c5dcc34a5971f100627c3d41240d837cdf70804dd35c`
- Stories: 50 (3 heroes + 10 cards + 37 ALSO), duplicate-scan flags: 0
- Stdlib-venv simulation: fresh venv without Pillow, different cwd, empty
  output dir, read-only repo copy — exit 0, output SHA-256 matches.
- Map revision (reviser, 27 Nov): header "WHERE IT HAPPENED" redrawn last
  on an opaque white chip (was covered by the North America landmass);
  pins 12 COLOGNE / 4 KYIV re-nudged apart — closest badge pair is now
  28.1 px (was 7.0 px), all 12 badges separated, pin 6 BOGOR untouched.
  Run it with: `python3 -m venv /tmp/sim-venv && /tmp/sim-venv/bin/python
  main.py` (with `MAKEFUN_OUTPUT_DIR` pointing at an empty dir).
