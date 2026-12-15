# Paper Kraken Run Walk Forward Study On 2

<!-- drafted by the CIOS dev queue (job #11685, model tier large); merged on green CI, reported -->
## Paper Kraken: Run walk-forward study on 2026-Q2 BTC ranges

This paper-only historical backtest report covers execution of walk-forward expanding analysis on 2026-Q2 BTC ranges using CIOS kernel components. The study relies on paper_kraken_backtest.c for session filtering and walkforward.c for regime-strat logic. All operations remain confined to test vectors and historical replay. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The process invokes cios-model with the specified fallback chain of gemini, then groq, then openrouter, then local inference. Kernel sources such as paper_regime.c and walkforward_anchor.c supply the required regime thresholds and anchor-date scheduling. Acceptance criteria demand real logic changes in the target files, with tests that fail in the absence of those changes. Host gate verification plus green CI status provide the final evidence.

Test output logs confirm stability across the Q2 window. The unified diff isolates the minimal updates to parameter windows and return arrays. Total word count and structure follow documented constraints for usable queue entries.
