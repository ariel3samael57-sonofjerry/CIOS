# Paper Kraken Generate Equity Curve Varia

<!-- drafted by the CIOS dev queue (job #10143, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate equity curve variance report across 50 seeds

This document describes the production of a paper-only statistical summary that measures equity curve variance across fifty independent seeds. All work stays inside testnet boundaries with no mainnet activity, real wallets, keys, or live orders permitted. Invocation occurs through cios-model using the ordered fallback chain of gemini, then groq, then openrouter, and local execution as the final option. Functional logic resides inside the target module so that tests fail without the change. The host gate must pass and CI must report green before any merge. Evidence takes the form of captured test output plus the exact diff that introduced the report generator. The summary draws on existing kernel components for fitness evaluation and monte carlo sampling to compute variance metrics without introducing new stubs. Output remains a concise textual report suitable for later ingestion by queue processing tools.
