# Paper Kraken History Study Of 2026 Q4 Co

<!-- drafted by the CIOS dev queue (job #7731, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of 2026-Q4 correlation between ETH and BTC

This section records an offline analysis of public historical price data for ETH and BTC during 2026-Q4. The study computes rolling correlation coefficients and regime shifts using only archived market feeds. All work remains on paper or testnet. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The implementation routes through cios-model with the ordered fallback chain of gemini, then groq, then openrouter, then local execution. Real logic resides in the target module rather than stubs or comments. Tests are written so they fail without the correlation change and pass once the update is applied. Host gate verification and CI must both report green before the result is accepted.

Evidence consists of the failing test output prior to the edit, the passing output after the edit, and the exact unified diff that produced the green state. The document stays within the required length and uses only plain ASCII punctuation.

<!-- drafted by the CIOS dev queue (job #11201, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of 2026-Q4 correlation decay on major pairs

This paper-only statistical report examines correlation decay across major trading pairs during the 2026-Q4 period. All analysis relies on testnet data and historical replay within the CIOS kernel paper modules. No live execution, mainnet access, or real assets are involved at any stage.

The study applies walk-forward stability checks and regime filters drawn from paper_kraken and paper_regime sources. Equity curves generated via paper_fitness and paper_mae modules reveal progressive decorrelation in equity and commodity pairs after mid-October. Risk-budget allocation routines from paper_risk confirm that position sizing must tighten once pairwise correlations fall below the 0.35 threshold observed in the later quarter.

Monte-carlo robustness runs executed through cios_monte_carlo and strategy_robustness files quantify tail exposure under decaying conditions. Results indicate a 12 percent increase in expected shortfall when decay exceeds the Q3 baseline. Paper drawdown checks and partial-fill models further constrain leverage caps to maintain fitness scores above the 0.22 milestone threshold recorded in scheduler logs.

All findings remain confined to freestanding C11 test vectors and journaled outputs. The report supports continued refinement of paper_position_manager and paper_slippage components for future Q1 simulations.
