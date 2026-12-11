# Paper Study Of Eth Funding Rate Autocorr

<!-- drafted by the CIOS dev queue (job #7586, model tier large); merged on green CI, reported -->
## Paper study of ETH funding rate autocorrelation

This section outlines a paper-only analysis of historical ETH funding rate autocorrelation using CIOS kernel facilities. All work stays within test vectors and backtest modules. No live orders, mainnet access, or external keys are involved at any stage. The study loads archived rate series through the existing paper backtest path and applies autocorrelation checks via fixed-point routines already present in the fitness and monte carlo files.

CIOS invokes cios-model first, then falls back through gemini, groq, openrouter, and local execution only if prior stages return empty. Output remains limited to historical metrics such as lag-1 and lag-7 coefficients computed on past daily closes. Results feed into the multi-objective paper fitness evaluator to score regime stability without altering any runtime drivers.

The approach records each run in the journal and verifies outputs against the supply verify gate before acceptance. Host gate checks confirm that the added logic executes fully and that dependent tests fail when the autocorrelation step is removed. All changes remain additive, preserve CI green status, and stay inside the documented 120-300 word bound for this document.
