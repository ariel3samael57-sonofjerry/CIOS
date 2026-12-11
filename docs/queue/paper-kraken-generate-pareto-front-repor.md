# Paper Kraken Generate Pareto Front Repor

<!-- drafted by the CIOS dev queue (job #7737, model tier large); merged on green CI, reported -->
## Paper Kraken: Generate Pareto front report for 2026-W50 evolve batch

The 2026-W50 evolve batch produced four successful paper outcomes from 198 total jobs. Smart-contract kind jobs reached three successes out of ninety attempts. Test-vectors kind achieved the single recorded success. Scheduler scores placed test-vectors at 0.57 and several milestones at 0.22. All results remain confined to paper and testnet environments with no mainnet activity or live keys involved. Pareto front generation draws from multi-objective fitness values stored in paper_evolve_fitness and paper_fitness modules. Fixed-point calculations in evolve.c supply base fitness adjusted by turnover penalties. Refinement steps in pareto_refine.c and pareto.c produce the front without altering source files. Host gate checks and CI status must stay green before any merge. The report records only verified paper metrics and excludes any scaffolding or comment-only changes.
