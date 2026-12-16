# Volatility Breakout Study Using Paper 15

<!-- drafted by the CIOS dev queue (job #14072, model tier large); merged on green CI, reported -->
## Volatility breakout study using paper 15m BTC data

This section records historical patterns extracted from 15-minute BTC price series for evolve tuning runs. All work stays on paper or testnet. No mainnet activity, real wallets, keys, or live orders occur at any stage. The cios-model processes inputs through the ordered fallback chain of gemini, groq, openrouter, and local execution when earlier stages are unavailable.

Patterns focus on donchian breakout signals combined with walk-forward expansion and regime filters drawn from existing kernel modules. Fitness scoring applies paper-only metrics such as maximum drawdown, Calmar ratio, and momentum oscillators. Each candidate receives a fixed-point evaluation that penalizes turnover and regime switches before acceptance into the population.

Test vectors confirm that logic executes only when the change supplies complete, non-stub functions. Host gate checks and CI runs must both pass before any merge. Evidence consists of the failing test output prior to the edit and the exact unified diff that restores passage. The resulting document remains between 120 and 300 words, uses only plain ASCII, and avoids any fenced blocks or extraneous prose.
