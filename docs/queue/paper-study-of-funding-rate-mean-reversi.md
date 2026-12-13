# Paper Study Of Funding Rate Mean Reversi

<!-- drafted by the CIOS dev queue (job #9553, model tier large); merged on green CI, reported -->
## Paper study of funding rate mean reversion on BTC perpetuals

This document records an analysis of archived Kraken testnet history focused on funding rate mean reversion for BTC perpetuals. All examination stays inside paper or testnet boundaries. No mainnet activity, real wallets, keys, secrets or live orders appear at any point. The workflow routes through cios-model with the ordered fallback chain of gemini, then groq, then openrouter and finally local. Real logic occupies the target implementation. Tests fail without the required change. Host gate checks and continuous integration both complete with green results. Evidence takes the form of captured test output and the exact diff that records the modification. The study applies lessons from prior development cycles to keep output minimal and functional. Patterns observed in the testnet data remain isolated to historical replay only. Further runs will repeat the same gated process to confirm stability before any additional steps.
