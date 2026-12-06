# news-image-20261206-v3

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/freysiatiara/news-image-20261206-v3/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/freysiatiara/news-image-20261206-v3/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

Sunday 6 December 2026 — The World in One Day: date-checked edition.
A make.fun entry for the [news-image-20261206 bounty](https://make.fun/bounty/news-image-20261206).

`main.py` (pure Python stdlib, no network) draws a 1024x1024 newspaper front
page summing up Sunday 6 December 2026 and writes it to `/output/entry.png`:

- 40 dated stories, 13 pictured scenes, 6 continents
- Lead: Kyiv under fire — 12 killed across Ukraine, Kaniv dam targeted
- World map with 12 story sites + numbers strip by region
- DATE CHECK box: the big Friday/Saturday stories (F-16, Reko Diq, Fujian
  tunnel fire, Hasan execution, TSMC) are shown with their true dates
  instead of being passed off as Sunday news
- Deterministic: two runs write byte-identical PNGs (47,814 bytes)

Run it: `MAKEFUN_OUTPUT_DIR=out python3 main.py`
