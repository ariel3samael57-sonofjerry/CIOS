# Generate Paper Backtest Report On 2026 Q

<!-- drafted by the CIOS dev queue (job #12582, model tier large); merged on green CI, reported -->
## Generate paper backtest report on 2026-Q4 range-bound regimes

This offline historical study examines range-bound regimes in 2026-Q4 data using only paper backtest paths. The process invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution if needed. All runs stay within test vectors and paper fitness modules such as paper_backtest.c and walkforward.c. No mainnet activity, live orders, or external keys occur at any step. Real logic updates target the regime detection and drawdown checks so that existing tests fail without the edit. Host gate verification plus full CI must pass before any merge. Evidence consists of captured test output and the exact unified diff that produced the passing state. The approach follows additive drive rules and selects the smallest change set that satisfies the acceptance criteria.
