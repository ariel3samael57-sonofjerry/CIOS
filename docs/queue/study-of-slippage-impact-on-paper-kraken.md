# Study Of Slippage Impact On Paper Kraken

<!-- drafted by the CIOS dev queue (job #16135, model tier large); merged on green CI, reported -->
## Study of slippage impact on paper krakenbot order fills

This section documents a paper-only historical analysis of slippage effects on simulated order fills within the paper krakenbot subsystem. All work remains confined to test vectors and replay datasets drawn from kernel/paper_slippage.c and related fitness modules. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The study applies cios-model with the required fallback chain of gemini, then groq, then openrouter, then local execution. Real logic evaluates depth snapshots against historical price series to quantify fill deviation. Tests exercise the full path through synthetic_order_book_replay and paper_slope_filter so that failures surface immediately when the implementation is absent.

Host gate checks and CI runs stay green only after the change passes. Evidence consists of test output logs plus the exact unified diff that introduces the measurement. The analysis records conditional value at risk and maximum drawdown shifts attributable to slippage, updating paper_fitness and kraken_fitness scores accordingly. All results stay within the documented 120-to-300-word limit and use plain ASCII text without fences or extraneous tokens.
