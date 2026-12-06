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
- Preflight: 4/5 PASS (FEE, OPEN, README, SIZE). ABOUT fails ONLY because
  the GitHub repo does not exist yet — `gh repo create` is rate-limited
  by GitHub ("You have created too many repositories, too quickly"),
  retried 5x over ~40 min, still blocked at 17:45 WIB. Finisher: retry
  `gh repo create news-image-20261206-v3 --public`, push commit
  eaaf4f1, set homepage https://make.fun/bounty/news-image-20261206 +
  topic `makefun`, then re-run preflight (expect 5/5).
- Kit check (kit level 129; site is 138 — re-download nudge IGNORED per
  task): 13 passed, 1 failed, 5 skipped, 5 at-submission. The 1 fail is
  thinking_priced (0 usage rows — EXPECTED, rows attach after the run).
  thinking_reproduces 42.3% (322/761 authored; entrypoint 267 authored
  lines), thinking_revised 8 messages, thinking_own_work pass,
  transcripts_run_record pass, thinking_in_window pass.
- Bundle: ~/workspace/makefun/news-image-20261206-v3-bundle.tar.gz
  (394,125 bytes, sha256 f52d0672adda26a0d990ef6f2e37a574eb0907bd48e2801a513860174f1f4640),
  3 sessions, declared muse-app 1.3 / muse / muse-spark-1.3 / default,
  MCP none, prompt scheduled via "makefun adu-nasib coordinator run".
- Prompt file: ~/workspace/makefun/prompt_ni6_v3_20261206.txt

## Finisher steps (usage + re-bundle + submit)
- Usage rows are NOT written yet (Muse writes them when this run ends).
  Finisher runs this exact SELECT via muse.db, agent_ids
  cc2fe245-9e1b-4019-9838-19f2747c196d (this builder),
  e5c35b4f-a8d7-499c-b0a1-643b19f283a6 (parent coordinator),
  79154373-7f6e-4fc6-aeb1-c52dd8ae4b83 (main session), writes rows
  unchanged to ~/workspace/makefun/muse-usage-ni6-v3-20261206.jsonl:
  SELECT u.agent_id AS agent_id, u.message_id AS message_id,
  u.created_at AS created_at, u.input_tokens AS input_tokens,
  u.output_tokens AS output_tokens, a.model AS model
  FROM agent.agent_message_token_usage u
  JOIN agent.agents a ON a.agent_id = u.agent_id
  WHERE u.agent_id IN ('cc2fe245-9e1b-4019-9838-19f2747c196d',
  'e5c35b4f-a8d7-499c-b0a1-643b19f283a6',
  '79154373-7f6e-4fc6-aeb1-c52dd8ae4b83')
  ORDER BY u.created_at DESC LIMIT 500
- Re-bundle with --muse-usage <file> added (same other flags), re-check
  (expect 14/0), then submit --keypair ~/workspace/makefun/makefun-keypair.json.
- Receipt: ~/workspace/makefun/news-image-20261206-v3-receipt.txt
