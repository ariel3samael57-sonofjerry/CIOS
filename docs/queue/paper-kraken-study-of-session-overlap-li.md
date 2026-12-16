# Paper Kraken Study Of Session Overlap Li

<!-- drafted by the CIOS dev queue (job #14556, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of session overlap liquidity on majors

This section documents a paper-only intraday analysis of liquidity patterns during session overlaps on major currency pairs. The work stays strictly within testnet and simulated environments. No mainnet activity, real wallets, keys, or live orders are involved at any stage.

The study draws on existing paper kraken modules for backtesting, filtering, and risk sizing. It examines how volume and spread metrics shift when London and New York sessions overlap, using historical replay data only. A cios-model pipeline with the ordered fallback chain gemini, groq, openrouter, then local handles regime classification and metric aggregation.

All changes target real logic inside the kernel sources rather than stubs or comments. New tests are added that fail before the update and pass after. Host gate checks and CI runs must both report green before any merge. Evidence consists of captured test output together with the exact unified diff that produced the passing state. The resulting document remains between 120 and 300 words, uses plain ASCII, and contains no code fences.
