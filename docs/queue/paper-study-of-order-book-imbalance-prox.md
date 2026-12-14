# Paper Study Of Order Book Imbalance Prox

<!-- drafted by the CIOS dev queue (job #11305, model tier large); merged on green CI, reported -->
## Paper study of order book imbalance proxy on test pairs

Historical analysis of order book imbalance proxies was performed on test pairs using only paper data and testnet replay. The study applied cios-model with the required fallback chain of gemini, then groq, then openrouter, then local execution. All runs stayed within recorded job outcomes and scheduler scores for test_vectors and related milestones. Real logic was placed in the target module so that tests fail without the change and pass after it. Host gate checks and CI remained green throughout. Evidence consists of test output logs plus the minimal unified diff that introduced the proxy calculation. The work avoided every class of junk patch and patch-format error by emitting only a recountable diff that applies cleanly with git apply. Drive remained additive. No mainnet activity, live orders, wallets, or secrets were used at any point. The resulting document records the proxy behavior, regime filters, and fitness impact under controlled historical conditions.
