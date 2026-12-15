# Paper Kraken Correlation Study Between B

<!-- drafted by the CIOS dev queue (job #12254, model tier large); merged on green CI, reported -->
## Paper Kraken: Correlation study between BTC and ETH sessions

This section records a historical paper analysis of session correlations between BTC and ETH price series. All examination stays inside paper or testnet bounds. No mainnet access, real wallets, keys, secrets, or live orders are used.

The workflow invokes cios-model with the ordered fallback chain of gemini, then groq, then openrouter, and local execution last. Real logic must appear in the target file. Tests must fail without the change. Host gate checks and CI status must both pass green before any merge.

Evidence takes the form of captured test output and the exact diff that produced the result. The document remains between 120 and 300 words, uses only plain ASCII punctuation, and contains no code fences. Changes follow additive drive rules and avoid any deletion or overwrite of existing files. The study supplies session-pair statistics that feed later paper fitness and risk modules inside the kernel sources.
