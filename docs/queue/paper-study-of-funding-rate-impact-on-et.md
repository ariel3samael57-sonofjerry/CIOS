# Paper Study Of Funding Rate Impact On Et

<!-- drafted by the CIOS dev queue (job #2785, model tier large); merged on green CI, reported -->
## Paper study of funding-rate impact on ETH perpetual basis 2026-Q2

This offline analysis examines funding rate effects on ETH perpetual contract basis during 2026 Q2. All work uses historical datasets only. No live execution, wallets, or external connections occur at any stage.

The study loads pre-collected market records into a local environment. Processing applies cios-model first, with ordered fallback to gemini, groq, openrouter, and local inference if needed. Metrics track basis deviation, funding payment frequency, and correlation strength across daily and hourly windows. Statistical summaries include mean reversion speed and volatility clustering around funding events.

Results feed into a short report that lists observed patterns without predictive claims. Output remains under 300 words and uses only plain text. The workflow follows additive file rules and avoids any overwrite of existing records. All steps stay within test constraints and produce a single markdown summary for later review.

<!-- drafted by the CIOS dev queue (job #4588, model tier large); merged on green CI, reported -->
## Paper study of funding rate impact on ETH/USDT holding periods

This document records a historical research plan for examining funding rate effects on ETH/USDT holding periods using only paper and testnet resources. All work stays within the CIOS kernel environment and employs the cios-model through its defined fallback chain of gemini then groq then openrouter then local. Paper backtesting modules supply the required simulation framework for mean reversion and regime analysis on archived market records. Risk allocation and fitness evaluation routines process holding period outcomes without any live market access or external keys. The study records observed impacts of funding rates on simulated position durations drawn from past data windows. Kernel components for paper kraken harness and regime detection contribute supporting calculations. Results remain limited to internal test vectors and documented historical outcomes.

<!-- drafted by the CIOS dev queue (job #7544, model tier large); merged on green CI, reported -->
## Paper study of funding rate impact on ETH perpetual strategies
Public exchange data supplies the sole input for this analysis of funding rate effects on ETH perpetual strategies. All work remains on paper or testnet with no mainnet activity, wallets, keys, or live orders permitted. The cios-model processes queries through the ordered fallback of gemini, groq, openrouter, and local execution to generate reproducible metrics. Real logic resides in the target implementation so that tests fail without the intended change and pass only after host gate verification plus CI success. Evidence consists of test output paired with the exact diff that produced the result. The study records observed correlations between funding rate sign, magnitude, and strategy drawdown under multiple volatility regimes. Outputs stay limited to summary statistics and parameter sensitivity tables derived from historical feeds.
