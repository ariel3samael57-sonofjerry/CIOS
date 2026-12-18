# Historical Study Of Kraken Order Book Im

<!-- drafted by the CIOS dev queue (job #16083, model tier large); merged on green CI, reported -->
## Historical study of kraken order book imbalance signals 2026

Paper data only forms the basis for all analysis of kraken order book imbalance signals in 2026. The CIOS kernel supplies paper_ob_imbalance_predict along with supporting routines in paper_ob_imbalance.c, paper_slope_filter.c, and paper_vwap.c. These components process historical snapshots under controlled conditions that exclude any mainnet access or live order flow. 

Cios-model runs first with the ordered fallback chain of gemini, groq, openrouter, and local execution to generate regime labels and imbalance forecasts. All experiments stay inside test vectors and walk-forward sessions that record equity curves, drawdowns, and correlation metrics. Kernel modules such as paper_risk.c and fitness_drawdown.c supply the required checks before any result is accepted. 

Host gate verification plus CI green status confirm that real logic executes in the target files. Test output shows failures when the imbalance predictor is removed, proving the change supplies measurable signal contribution. The study records only synthetic replay outcomes and never initiates external connections or position changes.
