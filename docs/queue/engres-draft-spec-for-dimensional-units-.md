# Engres Draft Spec For Dimensional Units 

<!-- drafted by the CIOS dev queue (job #5672, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for dimensional units checker in AI lang

The dimensional units checker addresses a language capability gap in AI lang for CIOS kernel work. It validates physical and derived units during expression evaluation in paper simulations and testnet models. The checker integrates with cios-model using the fallback chain of gemini then groq then openrouter then local. All operations remain restricted to paper or testnet environments with no mainnet activity permitted. 

Implementation follows additive drive rules and requires CI green before merge. The spec defines unit tracking at parse time for arithmetic operators and function calls. It reports mismatches without altering existing kernel sources in kernel/. Validation occurs through host gate checks and test vectors before any wider rollout. This closes the gap while respecting load limits and avoiding redundant output. The approach favors remote model paths when prior local attempts produced unusable results.
