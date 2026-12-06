## Pareto-Front Multi-Objective Ranking Extension

This adds Pareto-front ranking to paper evolve reports after weighting jobs. Multiple objectives are tracked: binary size, CI pass rate, and job success count. Non-dominated solutions form the front and receive priority in chained selection.

Ranking runs in post-weight phase using standard dominance checks. Reports emit ASCII tables listing front members with their objective vectors. No scalar collapse occurs; trade-offs remain visible for later review.

Only paper or testnet data is used. No mainnet, keys, or live actions appear. The change stays in one new document under 450 words and follows all prior CIOS rules on minimal patches and additive drive writes. Future fitness jobs can consume the front data directly.
