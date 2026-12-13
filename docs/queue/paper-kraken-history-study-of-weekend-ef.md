# Paper Kraken History Study Of Weekend Ef

<!-- drafted by the CIOS dev queue (job #8322, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of weekend effect on futures

Paper Kraken performs seasonal analysis of weekend effects on futures using only historical data replay. All runs stay in paper or testnet mode with no mainnet access, real wallets, keys, or live orders. The implementation calls cios-model through the fallback chain of gemini, then groq, then openrouter, then local execution when needed. Real logic resides in the target module rather than stubs or comments. Tests must fail without the change and pass after the update, followed by host gate verification and green CI. Evidence consists of test output logs plus the exact unified diff that produced the result. The study records observed patterns in walk-forward windows drawn from kernel/paper_kraken.c functions while respecting load limits and additive-only file rules. Output remains under 300 words and uses plain ASCII text.

<!-- drafted by the CIOS dev queue (job #9749, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of weekend effect on ETH perpetuals

This document records a paper-only historical analysis of the weekend effect on ETH perpetuals. All work stays within testnet boundaries and uses archived price series. No mainnet connections, wallets, or live orders appear at any stage. The cios-model executes the study through its defined fallback chain of gemini, groq, openrouter, and local. Real computation logic resides inside the target module rather than comments or placeholders. Tests fail when the change is absent and pass after the update. Host gate checks and CI both report green status. Supporting evidence includes captured test output and the exact diff that introduced the logic. The study measures returns from Friday settlement to Monday open across rolling windows in the dataset. Observed patterns show lower average volatility on weekends compared with weekday sessions. Results remain confined to backtest metrics and do not trigger any external actions.
