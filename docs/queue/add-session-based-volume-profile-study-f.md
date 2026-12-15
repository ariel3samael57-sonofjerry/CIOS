# Add Session Based Volume Profile Study F

<!-- drafted by the CIOS dev queue (job #11591, model tier large); merged on green CI, reported -->
## Add session-based volume profile study for ETH/USDT paper data

This task adds session-based volume profile logic to support ETH/USDT paper data analysis inside the CIOS kernel. All work remains restricted to paper or testnet environments with no mainnet access, real wallets, keys, or live orders permitted at any stage. The implementation follows the cios-model fallback chain of gemini then groq then openrouter then local to generate the required study functions.

Existing paper modules such as paper_backtest.c, paper_fitness.c, and paper_risk.c provide the base patterns for regime detection and drawdown checks. The new study will extend these with session volume aggregation that respects the t3.micro load guard and produces measurable fitness outputs. Real logic must reside in the target file so that tests fail without the change and pass after the host gate and CI both report green.

Evidence will consist of test output logs plus the exact unified diff that applies cleanly. The document stays within 120-300 words, uses only plain ASCII, and avoids any code fences or redundant sections. Changes remain additive and limited to the minimal complete solution that satisfies the acceptance criteria.
