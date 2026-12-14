# Paper Kraken History Study Of Fat Tail E

<!-- drafted by the CIOS dev queue (job #11233, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of fat-tail events on testnet

Paper Kraken performs volatility research on historical testnet data only. The study examines fat-tail events through modules such as paper_kraken.c, paper_drawdown.c, paper_mae.c, paper_fitness.c, and fitness_es_tail.c. These components compute metrics including maximum drawdown, mean absolute error penalties, and expected shortfall tails using fixed-point arithmetic and walk-forward methods. All processing stays within the kernel sources under paper-only constraints. No mainnet access, real wallets, keys, or live orders are involved at any stage. The workflow relies on cios-model with the specified fallback chain for regime detection and parameter stability checks. Acceptance requires functional logic that passes host gate verification and CI runs. Evidence consists of test output logs and the exact unified diff that introduces the change. The approach follows additive documentation rules and avoids any scaffolding or comment-only modifications.
