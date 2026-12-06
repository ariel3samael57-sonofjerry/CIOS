# Gap Report For Linalg Missing Ops In Sky

<!-- drafted by the CIOS dev queue (job #2359, model tier large); merged on green CI, reported -->
## Gap report for linalg missing ops in Skynet

The engineering app filed this report after running matrix operations against Skynet. Current kernel sources lack core linear algebra support required for reliable model-driven tasks. Missing items include matrix multiplication, transposition, inversion, and basic decomposition routines. These absences affect evolve, learn, and related modules that depend on numeric stability during paper evaluations. The chosen path routes requests through cios-model with the ordered fallback gemini then groq then openrouter then local. All activity remains confined to paper or testnet settings with no mainnet, wallets, or live orders. The schedule favors a mid remote model to reduce risk of incomplete results. Review of listed files shows no existing linalg primitives, confirming the gap. Any future addition must stay additive, pass CI, and avoid unnecessary files or cycles. This keeps the change set small and verifiable before merge.
