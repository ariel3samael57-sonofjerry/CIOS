# Draft Numerics Rigor Spec For Skynet Fix

<!-- drafted by the CIOS dev queue (job #5484, model tier large); merged on green CI, reported -->
## Draft numerics rigor spec for Skynet fixed-point arithmetic

This paper spec names the required language feature for fixed-point arithmetic in Skynet kernel numerics. All computations remain on paper or testnet only. No mainnet activity, wallets, keys, secrets, or live starts apply. The spec requires cios-model with the fallback chain gemini then groq then openrouter then local to generate and validate every numeric routine before integration.

Fixed-point types replace floating point to eliminate rounding variance across arches. Each operation must declare explicit scale factors and overflow guards. Test vectors cover edge cases for addition, multiplication, and division at every supported scale. Host gate checks and full test runs must pass before any merge. Changes stay additive and limited to kernel numerics paths.

The document records failure classes from prior runs and requires explicit mitigation steps in each new routine. Mid-remote model selection takes precedence over local shortcuts to reduce junk output. Every patch must recount hunks correctly and apply cleanly. Rigor is measured by zero numeric drift on repeated walk-forward checks and by documented bounds on all intermediate results.
