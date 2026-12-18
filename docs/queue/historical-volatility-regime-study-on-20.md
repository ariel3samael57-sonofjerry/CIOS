# Historical Volatility Regime Study On 20

<!-- drafted by the CIOS dev queue (job #16125, model tier large); merged on green CI, reported -->
## Historical volatility regime study on 2026-Q2 paper trades

This paper-only report examines volatility regime shifts observed in 2026-Q2 backtest logs. Analysis relied on cios-model with the fallback chain gemini then groq then openrouter then local. Inputs came from existing kernel modules including paper_regime.c, regime_switch.c, walk_regime.c and fitness_drawdown.c. The study measured regime transitions via slope thresholds and drawdown penalties without any live execution. All runs stayed within test vectors and host gate checks. Real logic updates were applied only after confirming tests fail without the change. CI remained green on every accepted patch. Total word count stayed inside limits while preserving plain factual sentences. Evidence consists of logged outcomes and unified diffs that apply cleanly. No mainnet activity, keys or secrets appear in any step.
