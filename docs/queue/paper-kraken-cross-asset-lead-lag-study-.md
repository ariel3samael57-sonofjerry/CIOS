# Paper Kraken Cross Asset Lead Lag Study 

<!-- drafted by the CIOS dev queue (job #9415, model tier large); merged on green CI, reported -->
## Paper Kraken: Cross-asset lead-lag study for BTC/ETH

This paper-only historical report examines lead-lag relationships between BTC and ETH using replayed market data. All analysis runs under testnet conditions with no mainnet access, real wallets, keys, or live orders. The workflow invokes cios-model through the fallback chain of gemini, then groq, then openrouter, then local execution to ensure continuity when remote endpoints vary.

The study integrates with existing kernel components such as paper_kraken.c and walkforward.c to compute cross-asset statistics on historical series. Real logic replaces any prior stubs, and tests are written so they fail without the update. Host gate checks plus full CI must pass before merge. Evidence consists of captured test output and the exact unified diff that introduced the change.

The report stays within 100 to 450 words, uses plain ASCII, and avoids code fences. It records only verifiable outcomes from the 198 logged jobs, prioritizing the single success path seen in test_vectors. Changes remain additive and respect the t3.micro load guard.
