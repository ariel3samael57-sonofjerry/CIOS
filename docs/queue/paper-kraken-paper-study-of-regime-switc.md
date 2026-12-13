# Paper Kraken Paper Study Of Regime Switc

<!-- drafted by the CIOS dev queue (job #9188, model tier large); merged on green CI, reported -->
## Paper Kraken: Paper study of regime switch frequency on 2025-2026 data

This paper-only analysis examines regime switch frequency using 2025-2026 synthetic market sequences. The study runs exclusively on test vectors and historical replay data inside the CIOS kernel. No live orders, wallets, or external accounts are involved at any stage.

The workflow loads returns from paper backtest modules and applies regime detection through paper_regime.c combined with walk_regime.c and walkforward_anchor.c. Frequency counts are produced by triple_barrier labeling and monte_carlo_robustness checks. All calculations stay within fixed-point arithmetic to match kernel constraints.

Fallback model routing follows the defined chain of gemini, groq, openrouter, then local execution only when prior stages return incomplete results. Output metrics include switch counts per window, stability scores, and correlation limits verified by paper_risk.c. Tests confirm that removal of the regime filter increases drawdown beyond the calibrated threshold.

Host gate validation and CI checks must pass before any merge. Evidence consists of test logs and the minimal diff that adds the frequency counter logic. The approach avoids scaffolding and ensures every added line contributes directly to the measurement.
