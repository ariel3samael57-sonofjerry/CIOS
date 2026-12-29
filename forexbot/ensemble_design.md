## Forex Ensemble Design

The ensemble architecture combines multiple independent sleeves that generate trade signals under distinct market regimes. Each sleeve operates on a separate hypothesis: H4 trend detection, sideways mean‑reversion, carry‑trade breadth across rates, and event‑driven veto. Sleeves never blend their outputs; instead, a regime gate evaluates the current market state and assigns a weight to each sleeve based on volatility, liquidity, and macro‑economic indicators. The gate produces a binary mask that enables only sleeves whose regime weight exceeds a configurable threshold.

A shadow LLM veto runs in parallel to each sleeve. It receives the raw sleeve signal, the current data contract, and a short context window, then returns a veto flag if the signal conflicts with higher‑level risk policies such as exposure limits, draw‑down caps, or prohibited instrument lists. The veto does not alter sizing; it only disables execution of the offending trade.

The allocator aggregates the enabled sleeve signals, applies deterministic sizing based on fixed risk per trade, and respects a global exposure ceiling. Execution is performed in paper‑only mode; all orders are marked executed=false and logged for post‑trade analysis. The design ensures no live orders, deterministic behavior, and full auditability while allowing future integration of additional sleeves.
