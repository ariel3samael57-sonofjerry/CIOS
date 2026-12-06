# Draft Units Aware Type Checker Specifica

<!-- drafted by the CIOS dev queue (job #2732, model tier large); merged on green CI, reported -->
## Draft units-aware type checker specification for AI lang

This research document closes the gap from prior ENGRES matrix work on type systems for AI lang. The specification defines a units-aware type checker that enforces dimensional consistency during expression evaluation and assignment. It runs under paper or testnet constraints only and avoids any mainnet activity. Generation uses cios-model with the ordered fallback chain gemini then groq then openrouter then local. The checker extends the minimal C subset compiler already present in kernel sources by adding unit annotations to the existing type lattice. It records mismatches as kernel events and surfaces them through the journal without altering core memory or process structures. Development stays additive and verifies each increment against available test vectors before further changes. The design keeps the implementation within the freestanding C11 limits of the kernel while supporting future AI lang extensions through the scheduler and evolve modules.
