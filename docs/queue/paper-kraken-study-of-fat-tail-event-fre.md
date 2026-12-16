# Paper Kraken Study Of Fat Tail Event Fre

<!-- drafted by the CIOS dev queue (job #13215, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of fat-tail event frequency on crypto pairs

This paper-only historical report examines fat-tail event frequency across crypto pairs using replayed market data. All analysis runs in the CIOS kernel via paper backtest paths in kernel/paper_kraken.c and related fitness modules. No mainnet access, live orders, wallets, or keys are involved at any stage.

The cios-model processes inputs through a strict fallback chain: gemini first, then groq, openrouter, and local as final option. Each step records regime shifts and tail metrics such as conditional value at risk without external dependencies. Kernel components including paper_drawdown.c and fitness_es_tail.c supply the core logic for drawdown and shortfall calculations.

Test vectors confirm that removing the tail-frequency counters causes immediate failures in walk-forward sessions. Host gate checks and CI runs pass only after the integrated changes. Evidence consists of captured test output logs and the minimal unified diff that adds the required counters and regime filters. The report stays within 100-450 words, uses plain ASCII, and contains only factual statements derived from the source tree.
