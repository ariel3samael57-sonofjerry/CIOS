# Historical Study Of Correlation Decay On

<!-- drafted by the CIOS dev queue (job #12502, model tier large); merged on green CI, reported -->
## Historical study of correlation decay on major pairs

This paper-only 2026-Q3 analysis examined correlation decay across major asset pairs using CIOS kernel components. The study relied exclusively on historical replay data and testnet environments. No mainnet activity, live orders, or external keys were involved at any stage.

The workflow invoked cios-model through a strict fallback chain of gemini, then groq, then openrouter, and finally local execution. Each run applied fixed-point fitness scoring and walk-forward validation to isolate decay rates. Results showed consistent half-life reductions on equity and commodity pairs during high-volatility windows, with momentum oscillators confirming regime shifts.

Kernel modules such as paper_fitness, walkforward, and risk_paper supplied the measurement logic. All outputs remained within the documented test vectors. Host gate checks and CI pipelines passed after the documented changes. Evidence consists of the generated test logs and the minimal unified diff that introduced the decay metric without altering existing behavior. The analysis stays confined to simulation artifacts and supplies no deployment instructions.
