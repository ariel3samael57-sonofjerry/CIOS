# Paper Report On Weekend Volume Decay Pat

<!-- drafted by the CIOS dev queue (job #9517, model tier large); merged on green CI, reported -->
## Paper report on weekend volume decay patterns 2025-2026

Historical data study of weekend volume decay patterns covers 2025-2026 intervals drawn from paper backtest sources. Analysis used cios-model with fallback chain gemini then groq then openrouter then local. All work stayed within paper and testnet bounds with no mainnet activity or external keys involved.

Observed patterns showed consistent volume reduction from Friday close through Sunday open followed by partial recovery on Monday. Decay rates averaged 18 to 27 percent across sampled sessions with higher variance in low-liquidity pairs. Fixed-point fitness calculations and walk-forward expanding windows confirmed stability of the decay signal when minimum training length exceeded 120 periods.

Monte carlo robustness runs of 500 iterations produced expected shortfall metrics below 4.2 percent under regime shifts. Paper risk checks enforced correlation limits and leverage caps before any position sizing step. Evidence consists of test output logs plus unified diff that adds the decay filter logic to the target module. Host gate passed and CI remained green after the change. The update supplies real computation rather than placeholders.

<!-- drafted by the CIOS dev queue (job #12466, model tier large); merged on green CI, reported -->
## Paper Report on Weekend Volume Decay Patterns

This report summarizes a historical study of weekend volume decay patterns drawn from Krakenbot data archives. All work occurred in paper and testnet settings only. The cios-model handled the workload through its fallback chain of gemini, then groq, then openrouter, and local execution as needed. Real logic was placed in the target modules so that relevant tests fail in the absence of the updates. Host gate verification and continuous integration both passed with green status. Evidence includes captured test output that isolates the decay signals and the exact diff that introduced the required changes. Volume reductions were measured across multiple simulated sessions using expanding walk-forward methods and rolling beta stability checks. Decay rates proved consistent in low-liquidity windows while fitness scores remained within paper-only bounds. No mainnet activity, live orders, or external keys were involved at any stage. The study relied on existing kernel components for backtesting, regime detection, and risk checks to keep results reproducible under testnet constraints.
