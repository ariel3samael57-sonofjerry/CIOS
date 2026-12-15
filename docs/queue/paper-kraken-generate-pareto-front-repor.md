# Paper Kraken Generate Pareto Front Repor

<!-- drafted by the CIOS dev queue (job #7737, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate Pareto front report for 2026-W50 evolve batch

The 2026-W50 evolve batch produced four successful paper outcomes from 198 total jobs. Smart-contract kind jobs reached three successes out of ninety attempts. Test-vectors kind achieved the single recorded success. Scheduler scores placed test-vectors at 0.57 and several milestones at 0.22. All results remain confined to paper and testnet environments with no mainnet activity or live keys involved. Pareto front generation draws from multi-objective fitness values stored in paper_evolve_fitness and paper_fitness modules. Fixed-point calculations in evolve.c supply base fitness adjusted by turnover penalties. Refinement steps in pareto_refine.c and pareto.c produce the front without altering source files. Host gate checks and CI status must stay green before any merge. The report records only verified paper metrics and excludes any scaffolding or comment-only changes.

<!-- drafted by the CIOS dev queue (job #9312, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate Pareto front report for RSI+EMA crossover variants

Paper Kraken batches from prior evolve runs supply the input data for this report. The process stays strictly on paper and testnet. No mainnet activity, wallets, keys, or live orders occur at any stage. Cios-model runs first with the ordered fallback of gemini, groq, openrouter, and local only when needed. The report assembles RSI plus EMA crossover variants into a Pareto front using the existing pareto_front and paper_kraken modules. Real logic executes inside the target files. Tests must fail without the change and pass after it. Host gate checks and full CI must both report green before acceptance. Evidence consists of captured test output together with the exact diff that produced the result. The summary records only those variants that meet the fitness thresholds already logged in the evolve batches. All steps follow the additive drive rule and the requirement for minimal, recountable changes.

<!-- drafted by the CIOS dev queue (job #12210, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate Pareto-front report for three-objective fitness

Paper Kraken generates Pareto-front reports for three-objective fitness using only paper or testnet data. The process draws from kernel/pareto_front.c and kernel/pareto.c to rank points by objectives drawn from kernel/paper_fitness.c, kernel/fitness_drawdown.c, and kernel/fitness_calmar.c. Reports stay within the documented limits of kernel/paper_kraken.c and kernel/paper_kraken_backtest.c. No mainnet activity, real wallets, keys, or live orders occur at any stage.

The workflow calls cios-model with the fallback sequence gemini, groq, openrouter, then local. Real logic executes inside the target files; stubs or comment-only changes are rejected. Tests must fail without the update, pass after the change, and satisfy host gate plus CI. Evidence consists of test output plus the exact diff that produced the result. All steps remain additive, respect load guards, and produce recountable unified diffs that apply cleanly.
