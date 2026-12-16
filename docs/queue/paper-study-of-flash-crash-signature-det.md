# Paper Study Of Flash Crash Signature Det

<!-- drafted by the CIOS dev queue (job #13727, model tier large); merged on green CI, reported -->
## Paper study of flash crash signature detection on BTC order books

Historical pattern analysis of BTC order books relies on paper-only replay of depth snapshots and synthetic sequences. The study applies cios-model with the fallback chain gemini then groq then openrouter then local to classify rapid imbalance and liquidity withdrawal events. All inputs derive from archived tick data processed through kernel routines such as paper_slippage, paper_vwap, and monte_carlo. No mainnet access, real wallets, keys, or live orders occur at any stage.

Logic added to the target file implements tail-risk filters and regime checks that reject non-matching sequences. Tests exercising these filters fail on the prior version and pass after the change. Host gate verification and CI runs complete green with matching evidence logs. The approach stays within documented paper constraints and records outcomes only for later review.
