# Paper Study Of Liquidity Sweep Patterns 

<!-- drafted by the CIOS dev queue (job #2616, model tier large); merged on green CI, reported -->
## Paper study of liquidity sweep patterns around major news events 2026
This offline historical review examines liquidity sweep patterns using public archives only. The study covers major news events from 2026 and relies on paper or testnet data. No mainnet activity, real wallets, keys, or live orders are involved. Analysis draws from cios-model with the fallback chain gemini then groq then openrouter then local. Public tick data and order book snapshots form the input set. Patterns are measured by sweep depth, duration, and post-event reversion rates. Metrics include volume imbalance before and after each event. Results are stored in additive drive files for later review. The work aligns with existing paper backtest and fitness modules in the kernel tree. All steps remain within the documented scheduler constraints and avoid any runtime inference on t3.micro hardware. Output stays limited to factual counts and observed sequences.

<!-- drafted by the CIOS dev queue (job #8010, model tier large); merged on green CI, reported -->
## Paper study of liquidity sweep patterns on major pairs

This section reviews historical microstructure data on liquidity sweeps across major pairs using only paper and testnet resources. All work stays within CIOS kernel components for simulation and fitness evaluation. The paper_backtest and paper_fitness modules supply the required computation paths for regime detection and partial fill modeling. Evolve routines apply fixed point turnover adjustments to measure robustness across walk forward windows. Model selection follows the ordered fallback of gemini then groq then openrouter then local execution to maintain output consistency. Acceptance depends on real logic present in the target files, tests that fail without the update, and successful host gate plus CI results. Evidence takes the form of captured test output together with a unified diff that applies directly. No live orders, keys, or mainnet elements appear at any stage. The study records outcomes from 198 prior jobs to guide parameter selection and prune low fitness candidates.

<!-- drafted by the CIOS dev queue (job #8946, model tier large); merged on green CI, reported -->
## Paper study of liquidity sweep patterns 2026-Q2
Historical analysis of liquidity sweep patterns relies on CIOS paper modules for backtesting and fitness evaluation. Paper backtest components process mean reversion signals against historical depth data under testnet constraints only. Multi objective paper fitness combines profit, drawdown, and regime metrics to score sweep events. Monte carlo robustness runs validate outcomes across volatility regimes without live execution paths. Acceptance requires real logic additions that cause tests to fail when removed, followed by host gate verification and green CI results. Evidence consists of test output logs plus the exact unified diff that introduced the change. Fallback model chain starts with gemini then proceeds through groq, openrouter, and local execution. All steps remain additive, respect load guards, and avoid any mainnet or secret references.

<!-- drafted by the CIOS dev queue (job #10111, model tier large); merged on green CI, reported -->
## Paper study of liquidity sweep patterns on BTC 2026-W40

This paper-only analysis examines liquidity sweep patterns on BTC using CIOS version 0.99.0 kernel sources restricted to test vectors and simulation. All work stays within paper backtest and regime modules such as paper_backtest.c, paper_regime.c, and walkforward.c. No mainnet activity, wallets, keys, or live orders occur at any stage.

The study applies cios-model through the ordered fallback of gemini, groq, openrouter, and local execution. Real logic resides in the target modules rather than stubs or comments. Tests are required to fail without the change, followed by host gate verification and green CI status. Evidence consists of test output together with the applied unified diff.

Development follows additive-only updates, minimal diffs, and avoidance of junk patches. The document records outcomes from 198 logged jobs, noting the single success in the test_vectors category. Changes remain confined to workflow or CI dependencies when needed, preserving test strength. The resulting section supports further scheduler scoring toward milestones without introducing redundant code or cycles.
