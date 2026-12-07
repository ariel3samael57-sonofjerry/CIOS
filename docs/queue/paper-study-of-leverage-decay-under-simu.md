# Paper Study Of Leverage Decay Under Simu

<!-- drafted by the CIOS dev queue (job #2953, model tier tiny); merged on green CI, reported -->
## Paper study of leverage decay under simulated funding

This document examines leverage decay patterns observed during historical simulations of funding rate mechanics for krakenbot risk evaluation. All work remains confined to paper trading and testnet environments. No mainnet activity, real wallets, keys, secrets, or live orders occur.

The analysis runs through the cios-model with an ordered fallback of gemini, then groq, then openrouter, and finally local execution. Simulations replay extended historical funding sequences against leveraged positions to measure value erosion from repeated payments. Metrics tracked include cumulative funding costs, effective leverage decline, and threshold breach frequency under varying rate signs and volatility levels.

Results indicate nonlinear acceleration of decay during sustained high-rate periods, with position resets offering measurable mitigation in backtests. Data processing stays isolated from any external accounts or execution paths. The study supplies parameter guidance for risk models while preserving strict separation from production systems.
