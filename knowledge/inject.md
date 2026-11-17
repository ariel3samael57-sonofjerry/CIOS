# CIOS lessons

Updated 2026-11-16 11:29 PM EST. Paper/testnet only. No secrets.

- Merge only when CI is green. Never commit .env, keys, or secrets.
- No mainnet, no real wallets, no live trading, no live orders.
- Drive is additive only: never delete or overwrite Drive files.
- Prefer changes in Skynet, Reptilian, AI lang, or SEAL; Python/shell only to bootstrap.
- Unified diffs must apply with `git apply` (recount hunks; avoid 3-way when blobs are missing).
- Respect the t3.micro load guard. Never run local LLM inference alongside evolve.

- Scheduler high scores: kind:test=1.25, backend:groq=0.55, kind:doc=0.26, backend:gemini=0.19, size:S=0.19, milestone:M0=0.19

- patch-format: Emit a recountable unified diff (--- a/ +++ b/) that applies with git apply; avoid 3-way when blobs are missing; include complete hunks. (seen 1x)
- If a required compiler or test runner is missing, classify `toolchain-missing` and use the allowlisted installer (`dnf`, project venv pip, official GitHub releases with checksums). No curl|bash.
- Do not invent GitHub repos; write them to `~/cios/out/repos_needed.md` for Ariel.

- Latest evolve/research notes (truncated, redacted):
- evolve_report_latest.md: # Kraken bot evolution report (PAPER ONLY) Run started 2026-11-16 06:15 PM EST; took 1419 s; seed 1794870901. Data: 15 pairs (same list the paper bot scans), 794 five-minute bars on the time grid. Kraken's public OHLC endpoint returns at most 720 bars per call, so history grows e
- evolve_report.md: # Kraken bot evolution report (PAPER ONLY) Run started 2026-11-16 12:21 PM EST; took 200 s; seed 1794849700. Data: 50 pairs (same list the paper bot scans), 723 five-minute bars on the time grid. Kraken's public OHLC endpoint returns at most 720 bars per call, so history grows ea
- evolve_report
