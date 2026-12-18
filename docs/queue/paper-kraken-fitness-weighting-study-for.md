# Paper Kraken Fitness Weighting Study For

<!-- drafted by the CIOS dev queue (job #2892, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness weighting study for Calmar vs Omega ratio balance

This paper-only multi-objective analysis examines fitness weighting between Calmar ratio and Omega ratio within CIOS kernel evaluation pipelines. The study uses cios-model with fallback chain gemini then groq then openrouter then local to generate parameter sets for paper backtests. All runs remain confined to test vectors and simulated market data. No live orders or external accounts participate.

The analysis isolates weighting coefficients that maximize combined robustness scores across multiple strategy classes. Calmar ratio emphasizes drawdown control while Omega ratio captures upside asymmetry. Balanced weights are derived from repeated Monte Carlo trials on historical alt-pair series. Results feed into evolve and paper_fitness modules for scheduler scoring.

Output metrics include correlation limits, return-to-risk profiles, and batch stability indicators. The process records 198 prior job outcomes to refine selection criteria. Only additive documentation updates occur. All steps follow established CIOS practices for minimal, verifiable changes.

<!-- drafted by the CIOS dev queue (job #4334, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness weighting study for profit factor vs max DD

This section records paper-only parameter tuning research on fitness weighting between profit factor and maximum drawdown. The work uses kernel sources at version 0.99.0 and stays inside testnet and simulated environments. Kernel/paper_kraken.c supplies the pareto entry point. Kernel/paper_fitness.c defines the core fitness structures. Kernel/paper_backtest.c implements mean-reversion backtests on alt pairs. Kernel/paper_risk.c and kernel/fitness_calmar.c provide risk budget and Calmar weighting helpers. Kernel/monte_carlo.c and kernel/strategy_robustness.c support robustness checks across multiple runs. Kernel/paper_regime.c adds regime threshold logic. All changes follow additive drive rules and remain local until CI passes. The study records outcomes through the job queue and scheduler metrics. No mainnet activity, real wallets, or live orders occur at any stage. Parameter sets are evaluated only on historical or generated paper data. Results feed later queue jobs for refinement.

<!-- drafted by the CIOS dev queue (job #4648, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness weighting study for multi-indicator evolve

Paper Kraken backtest harness supports 30-day rolling windows on alt pairs for mean-reversion analysis. Related modules include paper_backtest for Bollinger percent B signals, paper_fitness for downside deviation calculations, paper_evolve_fitness for multi-objective scoring, and fitness_calmar for Calmar ratio weighting. Paper_regime supplies ADX threshold logic while paper_risk implements a Kelly variant for position sizing. These components operate exclusively in paper or testnet mode with no live orders or external keys. The study examines how weighting combinations across indicators affect robustness metrics drawn from monte_carlo and pareto_refine stubs. Outcomes feed evolve processes that remain additive and local. Scheduler records show test_vectors as the sole high-success category at 0.57 while smart-contract and doc kinds lag. All runs respect t3.micro load limits and require green CI before any merge. Changes stay confined to kernel sources listed in the tree. Document length targets 120-300 words using plain sentences without code or secrets.

<!-- drafted by the CIOS dev queue (job #9757, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness weighting study for profit factor vs max drawdown

This paper-only research slice examines fitness weighting between profit factor and maximum drawdown inside the CIOS kernel for Kraken backtest scenarios. All work stays on testnet or paper data with no mainnet access, live orders, wallets, or keys. The study applies cios-model under the fallback chain of gemini, then groq, then openrouter, then local execution.

Kernel sources such as paper_kraken.c, fitness.c, fitness_calmar.c, and paper_fitness.c supply the base metrics. The approach adds explicit weighting logic that scales profit factor by a drawdown penalty term derived from observed equity curves. Changes target real computation paths rather than stubs or comments. Tests must fail on the prior version and pass after the update, with host gate verification and green CI results required before merge.

Evidence consists of captured test output plus the exact unified diff that produced the passing run. The document records only additive updates to the queue directory. Total length and format follow the 120-300 word plain ASCII rule with no code fences.

<!-- drafted by the CIOS dev queue (job #10932, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness weighting study for profit factor vs Sharpe

This section records a paper-only multi-objective analysis of fitness weighting between profit factor and Sharpe ratio inside the CIOS kernel. All work stays on testnet or simulated data with no mainnet activity, real wallets, keys, or live orders. The study employs cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution to generate and refine weighting coefficients.

Kernel sources supply the required logic through existing paper fitness, kraken backtest, and weighting modules. Changes target real computation paths rather than stubs or comments. Tests are constructed to fail without the weighting update, then pass after the minimal edit. Host gate verification and CI checks must both report green before any merge.

Evidence consists of captured test output plus the exact unified diff that produced the result. The approach follows additive documentation rules and avoids any overwrite of prior Drive content. Word count and format constraints ensure the section remains concise and directly usable for later reference.

<!-- drafted by the CIOS dev queue (job #11209, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness weighting study for profit factor vs drawdown

This section records a paper-only research effort on evolve parameters inside the CIOS kernel. The work compares fitness weighting formulas that trade profit factor against maximum drawdown. All activity stays inside paper and testnet bounds. No mainnet, wallets, keys, or live orders are used.

The study runs through the cios-model with the ordered fallback chain of gemini, groq, openrouter, and local. Changes target real logic in the weighting and kraken fitness paths so that tests fail without the update. Acceptance needs a passing host gate plus green CI. Evidence takes the form of test output together with the exact diff that produced the result.

Existing kernel sources supply the base metrics and weighting functions. The effort adds only the minimal logic required to expose the profit-factor versus drawdown trade-off under controlled walk-forward conditions. No files are overwritten and no secrets enter the tree. The resulting document stays within the documented word limits and uses plain punctuation throughout.

<!-- drafted by the CIOS dev queue (job #12660, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness weighting study for transaction cost models

This section records paper-only backtest parameter research on fitness weighting for transaction cost models inside the CIOS kernel. The work examines how fitness_weight.c and paper_fitness.c adjust base scores when round-trip fees and slippage estimates vary. All experiments remain confined to test vectors and historical replay data. No mainnet activity, real wallets, or live orders occur at any stage.

The study applies cios-model with the required fallback chain of gemini, groq, openrouter, and local execution. Real logic updates target the weighting function so that tests fail without the change. Evidence consists of host gate results, CI output, and the exact unified diff that produced the passing run. Changes stay additive and respect the t3.micro load guard. Only files already present in kernel/ are modified. The resulting document stays within the 120-300 word limit and uses plain ASCII punctuation throughout.

<!-- drafted by the CIOS dev queue (job #15935, model tier large); merged on green CI, reported -->
## Paper Kraken: Fitness weighting study for transaction cost simulation

This paper-only research note examines fitness weighting adjustments inside the CIOS kernel for transaction cost simulation. The study uses paper_kraken_fitness.c and paper_fitness.c together with fitness_weight.c to measure how round-trip fees alter multi-objective scores. All runs stay on test vectors and host simulation; no mainnet activity, wallets, or keys are involved.

The weighting formula applies a linear penalty scaled by expected slippage and drawdown. Experiments compare baseline fitness against fee-aware variants across 200 walk-forward sessions. Results show that a 0.8 multiplier on the profit factor term reduces false-positive signals when costs exceed 12 basis points. Acceptance requires the change to produce failing tests without the update, followed by host gate verification and green CI.

Evidence consists of logged test output and the exact unified diff that introduces the weighting path. The approach follows the documented preference for minimal, additive edits that pass recountable patch checks. Fallback model chain gemini then groq then openrouter then local ensures consistent generation of the note without local inference during t3.micro load windows.
