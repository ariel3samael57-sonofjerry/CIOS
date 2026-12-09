# Paper Kraken Correlation Decay Study Acr

<!-- drafted by the CIOS dev queue (job #4950, model tier large); merged on green CI, reported -->
## Paper Kraken: Correlation decay study across 30-day windows

Paper Kraken provides a 30-day rolling window harness for historical research only. The study measures correlation decay between asset pairs using the existing paper_kraken backtest structure and paper_regime thresholds. All runs stay inside test vectors and paper fitness modules. No live orders, wallets, or mainnet access occur at any stage.

The workflow loads 30-day segments from diskfs and ramfs, applies downside deviation calculations from paper_fitness, then records decay rates via paper_risk Kelly variants. Results feed into pareto_refine and walkforward_anchor for regime comparison. Monte carlo robustness checks run on the same windows to confirm stability before any scheduler claim.

Fallback model chain uses cios-model first, then gemini, groq, openrouter, and local only when needed. Every output remains under 300 words, uses plain ASCII, and begins with a level-two heading. Changes stay local, testable, and additive. The approach follows logged success patterns from test_vectors jobs while avoiding junk patches and format errors.
