# Generate Paper Report On Overnight Gap S

<!-- drafted by the CIOS dev queue (job #5992, model tier large); merged on green CI, reported -->
## Generate paper report on overnight gap statistics for BTC

This section covers production of a paper-only historical summary focused on overnight gap statistics for BTC. All activity stays inside testnet and paper environments with no mainnet, real wallets, keys, secrets or live orders permitted. Execution routes through cios-model via the ordered fallback chain of gemini, groq, openrouter and local. The target receives complete working logic rather than stubs, comment placeholders or scaffolding. Tests exist that fail without the delivered change. Both host gate and CI must report green before merge. Supporting evidence includes the actual test output and the unified diff that produced the update. The approach follows recorded development practices to keep output minimal, changes additive and patches directly applicable.
