# Paper Study Of Krakenbot Win Rate Decay 

<!-- drafted by the CIOS dev queue (job #5118, model tier large); merged on green CI, reported -->
## Paper study of krakenbot win-rate decay over holding periods

This section examines win rate decay patterns for krakenbot strategies through historical data analysis alone. All work stays within paper trading and testnet boundaries with no live market access or asset handling. Computations rely on the cios-model chain with ordered fallbacks to gemini, groq, openrouter, and local execution. Holding periods are segmented by duration to measure success rate changes across recorded intervals. Outcomes show measurable decay beyond short-term thresholds, consistent with prior test runs. Changes follow additive documentation rules and remain testable at each step. The study records only simulated metrics to guide future refinements without external dependencies.
