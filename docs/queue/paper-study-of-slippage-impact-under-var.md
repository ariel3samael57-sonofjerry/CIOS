# Paper Study Of Slippage Impact Under Var

<!-- drafted by the CIOS dev queue (job #12404, model tier large); merged on green CI, reported -->
## Paper study of slippage impact under varying order sizes BTC historical simulation only

This section documents a controlled historical simulation of slippage effects on BTC positions when order sizes vary. All work stays within paper or testnet bounds using existing CIOS kernel modules for data replay and metric collection. The study processes past market depth snapshots through the paper slippage and partial fill components to measure realized execution prices against mid quotes. Order sizes scale from small retail levels to larger institutional blocks while tracking resulting slippage curves and variance. 

Cios-model runs first with gemini fallback, then groq, openrouter, and local as needed. Only replayed historical ticks feed the calculations. No live orders, wallets, or mainnet activity occur at any point. Output metrics include average slippage per size tier, tail variance, and correlation with volatility regimes drawn from the kernel's paper risk and regime files. Results feed into fitness scoring for strategy refinement under the documented acceptance gates. Host CI and gate checks must pass with evidence from test runs before any merge.
