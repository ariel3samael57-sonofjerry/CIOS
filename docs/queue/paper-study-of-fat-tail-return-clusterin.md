# Paper Study Of Fat Tail Return Clusterin

<!-- drafted by the CIOS dev queue (job #5072, model tier large); merged on green CI, reported -->
## Paper study of fat-tail return clustering after high-volume bars

This section extends prior volatility research in the CIOS kernel by examining fat-tail return clustering that follows high-volume bars. The study uses only paper or testnet data and avoids any mainnet activity. Analysis draws on existing modules such as paper_backtest, paper_fitness, paper_regime, and paper_risk to measure clustering effects without introducing new live components.

High-volume bars are identified through volume thresholds derived from historical sequences. Subsequent returns are tracked for tail events using downside deviation and Calmar-weighted metrics already present in the fitness code. Clustering is quantified by counting consecutive extreme moves within fixed windows after each qualifying bar. Results feed into regime detection and risk-budget routines to refine paper-only strategy weights.

The approach stays within the documented scheduler priorities for test_vectors and related milestones. Output remains limited to static analysis of recorded sequences. No runtime inference or external keys are involved. The study produces updated parameter sets that can be validated through the existing claim and evolve paths once host gates confirm passage. All steps respect additive file rules and unified-diff formatting for any future kernel adjustments.
