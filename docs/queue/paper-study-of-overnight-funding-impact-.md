# Paper Study Of Overnight Funding Impact 

<!-- drafted by the CIOS dev queue (job #14248, model tier large); merged on green CI, reported -->
## Paper study of overnight funding impact on leverage

This section records history research performed for the paper risk module in CIOS version 0.99.0. All work stays on paper or testnet paths only. No mainnet activity, real wallets, keys, or live orders are involved at any stage. Sources examined include paper_risk.c, paper_drawdown.c, paper_position_manager.c, paper_risk_kelly.c, and paper_trailing_stop.c. These files supply the fixed-point fitness logic, drawdown checks, and partial-profit scaling used to model leverage under overnight funding costs.

The study isolates the effect of funding rates on position sizing by replaying historical equity curves through the existing kelly_fraction and regime_switch_penalty helpers. Overnight gaps are measured against paper_overnight_gap_risk and paper_slope_filter outputs. Results show that leverage caps derived from paper_leverage_cap must be tightened by an additional factor when funding exceeds the base regime threshold. All calculations remain inside the kernel's freestanding C11 environment and produce deterministic outputs suitable for later test_vectors runs.

Further steps require host gate verification plus CI green status before any merge. Evidence consists of test output logs and the exact unified diff that introduces the funding adjustment into the risk path. The approach follows additive-only updates and avoids any scaffolding or comment-only changes.
