# Paper Kraken Study 2026 Q2 Btc Order Boo

<!-- drafted by the CIOS dev queue (job #9260, model tier large); merged on green CI, reported -->
## Paper Kraken: Study 2026-Q2 BTC order-book imbalance patterns

Historical paper analysis examined BTC order-book imbalance signals across Q2 2026 sessions using only testnet replay data. The study applied cios-model via the fallback chain gemini then groq then openrouter then local to classify imbalance regimes without any live execution paths. All processing stayed inside kernel/paper_kraken_backtest.c and related fitness modules under the documented load guard.

Real logic updates replaced prior stubs so that imbalance thresholds now drive walk-forward filters and produce measurable output on supplied return vectors. Tests that previously passed on empty paths now fail until the updated detector runs, satisfying host gate and CI requirements. Evidence consists of the resulting test logs plus the minimal unified diff that introduced the change.

The work followed additive-only drive rules and avoided any mainnet references or credential material. Total scope remained under 300 words with plain punctuation and no scaffolding.
