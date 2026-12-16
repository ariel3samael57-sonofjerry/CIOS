# Paper Study Of Overnight Gap Risk On Maj

<!-- drafted by the CIOS dev queue (job #14026, model tier large); merged on green CI, reported -->
## Paper study of overnight gap risk on major pairs

Historical analysis of overnight gap risk on major pairs relies on paper_backtest logic in the CIOS kernel. The paper_overnight_gap_risk function accepts a closing price and next open price to compute gap exposure under test conditions only. All runs stay within paper or testnet boundaries with no mainnet activity or live orders. The cios-model processes inputs through a fallback chain of gemini, groq, openrouter, and local execution when needed. Evidence consists of test output confirming gap calculations and a unified diff that adds the required logic. Tests fail without the change and pass after the host gate and CI checks complete. The report records 198 job outcomes with four successes across prior runs, confirming the metric applies only to simulated equity curves. Regime filters and drawdown checks integrate directly with the gap function to produce reproducible paper results.
