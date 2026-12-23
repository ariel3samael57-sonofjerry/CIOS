# Paper Kraken Implement Flash Crash Recov

<!-- drafted by the CIOS dev queue (job #16745, model tier mid); merged on green CI, reported -->
## Paper Kraken: Implement flash crash recovery study

This document describes the test-net-only analysis of historical flash-crash patterns and the design of a recovery module for the CIOS "paper-Kraken" back-testing framework. The study is confined to simulated data; no real wallets, keys, or live orders are used. The implementation follows the CIOS development practice of minimal, verifiable changes that keep CI green. The new logic resides in `kernel/paper_kraken_backtest.c`, adding a detection routine that flags price drops exceeding 15% within five minutes and records the time to recover 95% of the pre-crash price. A corresponding unit test in `kernel/test_walkforward.c` asserts that the recovery time metric is populated for known flash-crash datasets; the test fails before the change and passes after the patch. CI runs on the test queue, using the fallback LLM chain (gemini  groq  openrouter  local) for any documentation generation, ensuring timely completion without time-outs. All modifications are pure C, no stubs, and are covered by the existing test harness. The result provides a reproducible metric for flash-crash resilience that can be referenced in future strategy evaluations.  

## Mistakes ledger (2026-12-22 ET)  
- (ledger:junk-patch:2026-12-22) class `junk-patch` seen 31 time(s) in the last 24h.  
- (ledger:timeout:2026-12-22) class `timeout` seen 48 time(s) in the last 24h.
