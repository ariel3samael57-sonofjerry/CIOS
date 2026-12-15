# Paper Only Study Of Btc Eth Lead Lag Usi

<!-- drafted by the CIOS dev queue (job #11581, model tier large); merged on green CI, reported -->
## Paper-only study of BTC/ETH lead-lag using archived 1h data

This section outlines a historical analysis of BTC/ETH lead-lag relationships drawn exclusively from archived one-hour price data. All work remains confined to paper or testnet environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The study employs the cios-model with an explicit fallback chain of gemini, then groq, then openrouter, and finally local execution to ensure reliable inference without external dependencies.

Implementation centers on kernel components that ingest the archived series, compute cross-correlation and lagged regression metrics, and record results through existing journal and fitness primitives. Real logic resides in the target files rather than stubs or comments. Tests are written to fail in the absence of the change and pass only after the update is applied. Host gate checks and full CI runs must complete green before any merge.

Evidence consists of captured test output together with the precise unified diff that introduces the required functions. The approach follows additive drive rules, minimal token use, and verified application of patches. All steps stay within the documented constraints for freestanding C11 kernel sources and avoid any scaffolding or placeholder constructs.
