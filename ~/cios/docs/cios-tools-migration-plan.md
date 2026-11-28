# Cios Tools Migration Plan

<!-- drafted by the CIOS dev queue (job #589, model tier mid); merged on green CI, reported -->
## Doc: cios_tools migration plan (keep originals until switched)

This plan cuts over each CIOS script to a cios_tools entry point behind a wrapper. The original script remains in place and unchanged until the wrapper passes all gates. The wrapper selects the cios_tools entry point, while the original path stays available as the rollback target. Rollback is a wrapper change only; no original file is deleted or overwritten.

Migration order is low risk first. Start with read-only inspection and reporting scripts. Then move build and test helpers. Move stateful or write-capable scripts last. Each step is a separate paper-only change with its own review.

Test gates for every step are: the wrapper and original produce equivalent output on fixed inputs; host and unit tests pass; the unified diff applies with git apply; CI is green; and a secret scan finds no .env, key, or wallet material. No step may weaken tests to hide a failure. If a backend times out, use the next remote in the chain rather than extending a single call.

No GitHub push, PR, or merge before 2026-12-01 06:00 ET. No mainnet, real wallets, live trading, or live orders. No OS image boot on EC2. Keep changes additive and preserve all originals until the switch is complete.
