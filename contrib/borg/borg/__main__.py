# CIOS lessons

Updated 2026-11-24 11:10 PM EST. Paper/testnet only. No secrets.

- Merge only when CI is green. Never commit .env, keys, or secrets.
- No mainnet, no live trading, no live orders.
- Drive is additive only: never delete or overwrite Drive files.
- Prefer changes in Skynet, Reptilian, AI lang, or SEAL; Python/shell only to bootstrap.
- Unified diffs must apply with `git apply` (recount hunks; avoid 3-way when blobs are missing).
- Respect the t3.micro load guard. Never run local LLM inference alongside evolve.

- Logged 198 job outcomes, 4 successes.
- kind `smart-contract`: 3/90 succeeded.
- kind `doc`: 0/57 succeeded.
- kind `code`: 0/22 succeeded.
- kind `kbot-selfdev`: 0/20 succeeded.
- kind `build`: 0/7 succeeded.
- kind `test`: 0/1 succeeded.
- kind `t
