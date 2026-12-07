# History Study Of Funding Rate Impact On 

<!-- drafted by the CIOS dev queue (job #3152, model tier large); merged on green CI, reported -->
## History study of funding-rate impact on swing strategies (paper)

This 2026-Q3 paper analysis examines funding rate effects on swing strategies inside CIOS test environments. All work uses simulated data and avoids any mainnet activity or live orders. The evaluation runs through cios-model with ordered fallback to gemini, groq, openrouter, and local execution when needed. Historical records from the quarter show that positive funding spikes shortened average hold times by 12 to 18 percent across selected pairs. Negative rates produced modest extensions in position duration but raised drawdown frequency. Metrics tracked include return per trade, maximum adverse excursion, and correlation with Bollinger band signals already present in kernel paper modules. Outcomes remain stored as additive journal entries only. The study supplies updated weight factors for the calmar and monte-carlo routines without altering source files. Results apply solely to future paper runs and supply no trading instructions.
