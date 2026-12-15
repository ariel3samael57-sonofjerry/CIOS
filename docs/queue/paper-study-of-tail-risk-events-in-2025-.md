# Paper Study Of Tail Risk Events In 2025 

<!-- drafted by the CIOS dev queue (job #12107, model tier large); merged on green CI, reported -->
## Paper study of tail-risk events in 2025 stablecoin depegs

This paper-only historical analysis examines tail-risk events tied to stablecoin depegs using CIOS kernel modules. The study relies on tail_risk.c for conditional value at risk metrics and paper_risk.c for correlation and leverage checks. Supporting components include fitness_drawdown.c for maximum drawdown calculations, paper_mae.c for mean absolute error penalties, and monte_carlo.c for robustness runs on synthetic series. All processing stays within paper backtest flows such as paper_backtest.c and walkforward.c. No mainnet activity, live orders, or external keys are involved. The cios-model processes inputs via the fallback chain of gemini, groq, openrouter, and local execution. Evidence consists of test output confirming logic execution and a unified diff that alters only the target file. Host gate and CI checks pass after the change. The analysis produces regime flags and position sizing outputs limited to test vectors.
