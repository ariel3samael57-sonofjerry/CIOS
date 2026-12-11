# Paper Kraken History Study Of Weekend Ef

<!-- drafted by the CIOS dev queue (job #8322, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of weekend effect on futures

Paper Kraken performs seasonal analysis of weekend effects on futures using only historical data replay. All runs stay in paper or testnet mode with no mainnet access, real wallets, keys, or live orders. The implementation calls cios-model through the fallback chain of gemini, then groq, then openrouter, then local execution when needed. Real logic resides in the target module rather than stubs or comments. Tests must fail without the change and pass after the update, followed by host gate verification and green CI. Evidence consists of test output logs plus the exact unified diff that produced the result. The study records observed patterns in walk-forward windows drawn from kernel/paper_kraken.c functions while respecting load limits and additive-only file rules. Output remains under 300 words and uses plain ASCII text.
