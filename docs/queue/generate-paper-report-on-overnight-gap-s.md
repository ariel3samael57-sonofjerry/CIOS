# Generate Paper Report On Overnight Gap S

<!-- drafted by the CIOS dev queue (job #5946, model tier large); merged on green CI, reported -->
## Generate paper report on overnight gap statistics for krakenbot

This section outlines generation of a paper report on overnight gap statistics for krakenbot. The work uses only historical public exchange data snapshots in paper or testnet mode. No mainnet connections, real wallets, keys, secrets, or live orders are involved at any stage.

Implementation calls cios-model through the ordered fallback chain of gemini, then groq, then openrouter, and finally local. The target must contain complete working logic rather than stubs or comment placeholders. Tests are required to fail in the absence of the change. Host gate verification plus full CI must both report green. Supporting evidence includes captured test output and the exact diff that produced the result.

All steps respect additive-only file rules and avoid any weakening of existing checks. The resulting report remains strictly historical and non-operational.
