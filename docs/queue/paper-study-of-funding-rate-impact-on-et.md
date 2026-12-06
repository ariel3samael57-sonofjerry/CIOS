# Paper Study Of Funding Rate Impact On Et

<!-- drafted by the CIOS dev queue (job #2785, model tier large); merged on green CI, reported -->
## Paper study of funding-rate impact on ETH perpetual basis 2026-Q2

This offline analysis examines funding rate effects on ETH perpetual contract basis during 2026 Q2. All work uses historical datasets only. No live execution, wallets, or external connections occur at any stage.

The study loads pre-collected market records into a local environment. Processing applies cios-model first, with ordered fallback to gemini, groq, openrouter, and local inference if needed. Metrics track basis deviation, funding payment frequency, and correlation strength across daily and hourly windows. Statistical summaries include mean reversion speed and volatility clustering around funding events.

Results feed into a short report that lists observed patterns without predictive claims. Output remains under 300 words and uses only plain text. The workflow follows additive file rules and avoids any overwrite of existing records. All steps stay within test constraints and produce a single markdown summary for later review.
