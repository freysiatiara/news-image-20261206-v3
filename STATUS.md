# STATUS — news-image-20261206 v3

## Entry
- Competition: news-image-20261206 (free, entryFeeUsd null), deadline
  2026-12-08T00:00:00Z (07:00 WIB 8 Dec 2026). Field 8,562 at build.
- Repo: freysiatiara/news-image-20261206-v3 (new, created after opens).
- Program: main.py, pure stdlib, draws 1024x1024 PNG to /output/entry.png.
- Final PNG: 47,814 bytes; sha256
  1dd8234466ca55456689d9aa89761bd2b4e4f7f638d2c1e5729f8e5753ffb69b
  (identical across two runs — deterministic 2x verified).
- Submit title (suggested, 71 chars): "Sunday 6 December 2026 — 40 dated
  stories, 13 pictured, date-checked".

## What v3 changes vs v2 (live: #242, judge 0.977949, paid line #50 = 0.985728)
- 40 dated stories (v2: 37), 13 pictured scenes, 6 continents.
- DATE CHECK box: F-16 (Fri 4 Dec), Reko Diq (Fri night 4 Dec), Fujian
  tunnel fire (Fri night 4 Dec), Hasan execution (Sat 5 Dec), TSMC
  groundbreaking (Fri 4 Dec US) shown with true dates, not as Sunday news.
- World map (12 sites) + numbers strip kept; strip computed from data.
- Lead stays Kyiv (pairwise winner, see below) — continuity with the
  mechanism that scored 0.977949 in dev.

## Pairwise selection (head-to-head, no rubric)
- Variant A (Kyiv lead) vs Variant B (Hormuz lead), same page otherwise.
- Builder's visual pairwise: A wins — B's lead headline (27 chars at
  scale 3) clips at the column edge and its scene is mostly empty sea;
  A's headline fits and its scene is dense (skyline, flag, smoke).
- Panel (sequential, 3 models): Ernie 5.5 Flash (OpenRouter) A, hcnsec
  step-5 A, crowllm nemotron-3.5-super-vl A. Panel 3-0 for A.
- Deciding factor: Kyiv is CONFIRMED (Reuters/BBC); Hormuz tanker claim
  is an unverified Iranian claim (REPORTED) — judge criterion 4 favours A.

## Rollback readiness
- Standing entry v2: 01a24a40-86f9-759d-ab8a-a9e264bdd61c, repo
  freysiatiara/news-image-20261206-v2 @ d73b4305, Kyiv lead, 37 stories.
- Final pick NOT changed in this session. v3 replaces v2 only when its
  submit lands (Force_Last). If v3 reveals worse, rollback to v2 via
  kit `final news-image-20261206 01a24a40-86f9-759d-ab8a-a9e264bdd61c`
  (verify via GET /api/competitions/news-image-20261206/final-entry).
- DO NOT touch NI5 v1 01a244d3 (final 7 Dec as-is).

## Verification
- Preflight: see preflight output (target 5/5).
- Kit check: target 13/1 (thinking_priced FAIL expected pre-submit —
  usage rows attach after the run; normal, not a failure).
- Bundle: ~/workspace/makefun/news-image-20261206-v3-bundle.tar.gz
- Prompt file: ~/workspace/makefun/prompt_ni6_v3_20261206.txt
- Usage file (finisher attaches rows):
  ~/workspace/makefun/muse-usage-ni6-v3-20261206.jsonl
