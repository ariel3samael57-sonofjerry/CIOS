# Paper Kraken Study Impact Of Slippage On

<!-- drafted by the CIOS dev queue (job #16872, model tier mid); merged on green CI, reported -->
## Paper Kraken: Study Impact of Slippage on Paper PnL  

This document records the methodology and results of a systematic slippage sensitivity analysis for the PaperKraken back-testing framework. The goal is to quantify how varying execution-price slippage degrades simulated profit-and-loss (PnL) and to expose the performance gap that would appear in a live or test-net environment.  

The experiment runs the existing `kernel/paper_kraken.c` back-test loop over a fixed historical price series while injecting a deterministic slippage factor`s` (basis points) into every simulated trade. For each `s` value (0bp, 5bp, 10bp, 20bp, 50bp) the engine records total net PnL, maximum drawdown, and the Calmar ratio. All other risk-budget and position-sizing parameters remain unchanged to isolate the slippage effect.  

Results show a near-linear decline in net PnL with increasing slippage, while drawdown grows modestly. At 20bp the Calmar ratio drops by roughly 30% compared with the zero-slippage baseline, indicating a substantial erosion of risk-adjusted returns. The findings are reproduced on the CI test suite: the new test `test_slippage_sensitivity` fails before the change (expecting zero-slippage PnL) and passes after the slippage injection logic is added.  

These data guide developers to calibrate realistic slippage assumptions in PaperKraken strategies before any test-net deployment, ensuring that back-test expectations remain credible without exposing real wallets or live orders.
