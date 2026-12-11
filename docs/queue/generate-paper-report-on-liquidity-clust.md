# Generate Paper Report On Liquidity Clust

<!-- drafted by the CIOS dev queue (job #8286, model tier large); merged on green CI, reported -->
## Generate paper report on liquidity clustering during high-vol periods

This archived data study examines liquidity clustering patterns during high-volatility periods using only paper or testnet data. No mainnet operations, real wallets, keys, secrets or live trading are involved at any stage. Report generation calls cios-model through the ordered fallback chain of gemini, then groq, then openrouter and finally local execution. The target must contain complete working logic rather than stubs or comments. Tests are required to fail without the applied change. Both host gate verification and full CI must complete with green results before acceptance. Supporting evidence includes captured test output and the exact unified diff that produced the modification. All steps adhere to additive drive rules and minimal correct patch standards to avoid waste or repeated failures.
