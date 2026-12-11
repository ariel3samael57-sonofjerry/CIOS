# Paper Kraken Historical Funding Rate Imp

<!-- drafted by the CIOS dev queue (job #6932, model tier large); merged on green CI, reported -->
## Paper Kraken: Historical funding rate impact on long bias strategies

This paper-only study examines how historical funding rates influence long bias strategies inside the CIOS kernel simulation layer. All work stays on testnet or paper data with no mainnet access, real wallets, keys, or live orders permitted at any stage. The analysis draws from kernel/paper_kraken.c and related modules such as paper_fitness.c and paper_position_manager.c to replay funding sequences against long positions.

Funding rate deltas are applied to position equity curves using fixed-point arithmetic already present in evolve.c. Long bias entries are filtered by regime signals from walk_regime.c and sized via paper-only risk rules in risk_paper.c. Walk-forward stability checks from paper_kraken.c confirm parameter robustness across successive funding windows without introducing new live paths.

Validation requires host gate passage plus CI green status before any merge. Tests must fail when the funding impact logic is removed, confirming the change supplies measurable behavior rather than comments or scaffolding. Output remains limited to documented metrics such as adjusted profit factor and drawdown under varying rate regimes. The study records results only in additive drive files for later review.
