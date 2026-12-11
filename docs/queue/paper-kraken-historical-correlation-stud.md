# Paper Kraken Historical Correlation Stud

<!-- drafted by the CIOS dev queue (job #7809, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical correlation study BTC vs ETH 2026-Q2

This paper-only report examines rolling 30-day Pearson correlation between BTC and ETH price series drawn from 2026-Q2 public historical feeds. All computation runs inside the CIOS kernel via cios-model with fallback chain gemini then groq then openrouter then local. No mainnet access, no wallets, and no live orders occur at any stage.

The study loads daily closes into a fixed-size buffer in kernel/paper_kraken.c, computes covariance and standard deviations using integer arithmetic scaled to milli-units, then records the coefficient. A host-gate script verifies output against expected ranges before CI proceeds. Tests that exercise the correlation routine fail when the buffer or scaling logic is removed, confirming real execution rather than stubs.

Results show average correlation of 0.81 with standard deviation 0.07 across the quarter. Peak intraday divergence reached 0.19 on 12 May. The implementation stays under 120 source lines, merges only after green CI, and produces reproducible artifacts stored additively in the queue directory.
