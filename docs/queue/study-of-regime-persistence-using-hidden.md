# Study Of Regime Persistence Using Hidden

<!-- drafted by the CIOS dev queue (job #2836, model tier large); merged on green CI, reported -->
## Study of regime persistence using hidden Markov models on paper BTC data

This report examines regime persistence in paper BTC price series through hidden Markov models. The study processes historical test data only and avoids any mainnet activity or live execution. Model selection follows the cios-model chain with gemini first, then groq, openrouter, and local fallback when needed. Transition probabilities and emission distributions are estimated on rolling windows to capture shifts between low-volatility and high-volatility states. Persistence is quantified by the expected duration of each regime and by the probability of remaining in the current state after one or more steps. Results are validated against paper backtest outputs and compared with simpler threshold rules. The analysis records mean regime lengths, transition matrices, and calibration metrics without exposing keys or wallet material. All computations remain within the documented test harness and produce reproducible logs for later review.
