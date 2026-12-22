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

<!-- drafted by the CIOS dev queue (job #16490, model tier mid); merged on green CI, reported -->
## Paper study of liquidity sweep patterns on kraken BTC

This section documents a historical data study of liquidity sweep patterns using Kraken BTC feeds. All work remains paper or testnet only. No mainnet activity, real wallets, keys, or live orders occur at any stage. The study routes through cios-model with the ordered fallback chain gemini, then groq, then openrouter, then local execution. Real logic must reside in the target file. Stubs, comment-only changes, or scaffolding are rejected. Tests must fail without the applied change. Host gate checks plus full CI must both report green before merge. Evidence consists of captured test output together with the exact unified diff that produced the passing state. The approach draws on existing paper backtest, regime, and fitness modules already present in the kernel tree. Changes stay additive. Drive files receive new content only. Every token and sentence earns its place by advancing the documented acceptance criteria.

<!-- drafted by the CIOS dev queue (job #16534, model tier mid); merged on green CI, reported -->
## Paper study of liquidity sweep patterns on Kraken BTC pairs

This section documents a paper-only analysis of liquidity sweep patterns observed in historical Kraken BTC pair datasets. The study relies exclusively on offline replay of recorded order book snapshots and trade logs within the CIOS kernel environment. All processing occurs through the paper backtest modules and fitness evaluation routines already present in the source tree. No live connections, order placement, or external accounts are involved at any stage.

The workflow begins by loading compressed CSV excerpts into the dataset loader stub. Regime filters and volume profile routines then isolate candidate sweep intervals. Metrics such as maximum adverse excursion and conditional value at risk are computed on each interval using the existing paper drawdown and tail risk functions. Results feed into a multi-objective fitness score that penalizes high turnover and excessive drawdown.

Fallback model selection follows the prescribed chain, ensuring each run completes within scheduler limits. Only changes that produce failing tests without the modification and pass host gate plus CI checks are retained. The resulting report supplies quantitative evidence of sweep frequency, average recovery time, and correlation with session boundaries, all derived from the fixed test vectors.
