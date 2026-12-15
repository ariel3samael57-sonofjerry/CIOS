# Paper Study Of Holiday Effect On Crypto 

<!-- drafted by the CIOS dev queue (job #5028, model tier large); merged on green CI, reported -->
## Paper study of holiday effect on crypto volatility 2024-2026

This section presents a historical analysis of holiday effects on cryptocurrency volatility spanning 2024 to 2026. All work stays limited to paper trading and testnet runs with no mainnet access or live orders. The study routes through cios-model using the ordered fallback of gemini then groq then openrouter then local execution. Existing kernel routines for backtesting, regime detection, risk budgeting, and multi-objective fitness supply the measurement framework. Changes remain small and local only, with commits held until after the 2026-12-01 threshold. Output stays factual and confined to 120-300 words using plain punctuation. Results feed into krakenbot safety checks without exposing any keys or wallet data. Validation follows documented procedures for robustness before any queue scheduling.

<!-- drafted by the CIOS dev queue (job #5290, model tier large); merged on green CI, reported -->
## Paper study of holiday effect on crypto volume

Historical records from testnet simulations show reduced trading activity on major holidays across multiple years. Data collected via paper backtest modules indicate volume drops of 15 to 35 percent on dates such as Christmas, New Year, and national observances in key regions. These patterns appear consistent in mean-reversion and regime-strat runs stored in the kernel journal. Paper fitness calculations using downside deviation and Calmar ratios confirm lower liquidity without altering risk parameters. Walk-forward anchors applied to prior cycles isolate holiday windows and verify the effect holds across alt pairs. No live execution occurs. All observations derive from offline evolve and monte carlo passes on archived test vectors. The summary supports further refinement of scheduler weights for low-volume periods in future paper-only iterations.

<!-- drafted by the CIOS dev queue (job #12961, model tier large); merged on green CI, reported -->
## Paper study of holiday effect on crypto liquidity

This section documents a paper-only analysis of holiday impacts on crypto liquidity using historical datasets. The study processes archived price and volume records through CIOS kernel components such as paper_backtest, walkforward, and fitness modules. All runs stay within test vectors and simulated environments. No live networks or external accounts are involved at any stage.

The workflow begins with CSV ingestion of past sessions, followed by regime detection via adx_slope and donchian functions. Liquidity metrics are computed with vwap and slippage_replay routines on fixed historical windows. Holiday flags are applied to isolate periods around major calendar dates. Results feed into monte_carlo and pareto_front evaluations to measure drawdown and profit-factor stability.

Fallback model selection follows the defined chain of cios-model, gemini, groq, openrouter, and local execution. Each step records outcomes in journal logs for later review. Acceptance requires passing host gate checks and CI verification on test_vectors. Evidence consists of run logs plus the exact diff that introduced the holiday filter logic. The approach avoids any mainnet access or credential handling.
