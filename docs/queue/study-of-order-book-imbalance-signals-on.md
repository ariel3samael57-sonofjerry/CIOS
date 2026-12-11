# Study Of Order Book Imbalance Signals On

<!-- drafted by the CIOS dev queue (job #8020, model tier large); merged on green CI, reported -->
## Study of order book imbalance signals on paper krakenbot

This section examines order book imbalance signals within the paper krakenbot framework for historical microstructure analysis. All work remains restricted to paper or testnet environments with no mainnet activity, real wallets, keys, or live orders permitted. The approach relies on cios-model using the fallback chain of gemini followed by groq, openrouter, and local execution when needed.

Relevant kernel sources include paper_kraken.c for walk forward stability checks, paper_slippage.c for depth snapshot replay, paper_position_manager.c for partial profit scaling, and synth_mean_reversion.c for controlled signal generation. Additional files such as paper_risk.c, paper_mae.c, and paper_partial_fill.c supply supporting metrics for position sizing and expected shortfall under test conditions.

The study records test output and unified diffs that demonstrate real logic additions passing host gate and CI requirements. Changes target only paper-only paths and maintain additive updates to existing structures. Evidence consists of failing tests prior to the edit, successful runs after, and confirmation that the host gate clears without weakening any checks.
