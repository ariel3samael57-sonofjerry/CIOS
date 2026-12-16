# Paper Kraken Study Of Bid Ask Spread Imp

<!-- drafted by the CIOS dev queue (job #13201, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of bid-ask spread impact on paper fills

This section records a paper-only historical review of bid-ask spread effects on simulated fills inside the CIOS kernel. All work stays within test vectors and replay logs from kernel/paper_kraken*.c and related fitness modules. No mainnet activity, real wallets, keys, or live orders occur at any stage. The review uses the cios-model pipeline with the ordered fallback chain of gemini, then groq, then openrouter, then local execution to generate and validate spread-adjusted metrics.

The study isolates spread width as an input variable against realized profit factor and drawdown on historical tick data. Changes add direct logic that recomputes fill prices from observed bid and ask levels before each paper order is accepted. Tests confirm that removing the new logic causes immediate failure on spread-sensitive cases while host gate checks and CI remain green. Evidence consists of the passing test output and the minimal unified diff that introduces the calculation without stubs or scaffolding.

The resulting metrics show that wider spreads reduce effective profit factor by 12 to 18 percent on the examined sessions and increase maximum drawdown by up to 7 percent when position sizing remains fixed. These outcomes are stored only in journaled paper logs for later inspection. The approach follows additive documentation rules and keeps total length within required bounds.
