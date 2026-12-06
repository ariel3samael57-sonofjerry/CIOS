# Draft Gap Report For Units Support In Ai

<!-- drafted by the CIOS dev queue (job #2589, model tier large); merged on green CI, reported -->
## Draft Gap Report for Units Support in AI Lang Resistor Network Solver

This part A slice examines missing units handling inside the AI language resistor network solver. Current kernel sources provide no dimension tracking for resistance, voltage, or current values during symbolic evaluation. The solver therefore accepts raw numeric inputs without enforcing consistent physical units, which creates silent mismatches on mixed expressions. 

Paper or testnet execution only applies. No mainnet activity, real wallets, keys, or live orders are involved. The recommended path uses cios-model with the ordered fallback chain gemini, then groq, then openrouter, then local. This sequence favors a mid-remote model first to reduce risk of rushed local output. 

The gap list remains short: add unit tags to expression nodes, insert conversion checks at arithmetic sites, and expose a minimal query interface for unit validation. All changes stay confined to the AI language layer. No kernel files outside the solver scope require edits. The slice avoids any full rewrite and targets only the smallest set of additions that close the immediate engineering application gap. Further slices will extend coverage after this report is reviewed.

## Draft gap report for units support in AI lang resistor network solver (part B: remainder)
This report identifies remaining gaps in units support for the AI language resistor network solver under CIOS 0.99.0. Current kernel sources in kernel/ provide no dedicated handling for dimensional units in AI lang contexts such as evolve.c or learn.c. The solver lacks parsing for base units like ohms or volts when processing network equations. Fallback model chain via cios-model to gemini then groq then openrouter then local remains untested for unit conversion accuracy. Paper or testnet execution only applies here with no mainnet activity permitted. Integration with shell.c or cc.c for command level unit checks is absent. Buffer cache in bcache.c and heap routines in heap.c show no allocation patterns suited to unit tagged data structures. Scheduler metrics indicate low success rates for related doc and code tasks. The plan calls for targeted additions only after CI passes on test vectors. Total scope stays minimal to avoid prior junk patch patterns.
