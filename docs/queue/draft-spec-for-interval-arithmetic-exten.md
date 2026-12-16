# Draft Spec For Interval Arithmetic Exten

<!-- drafted by the CIOS dev queue (job #13999, model tier large); merged on green CI, reported -->
## Draft spec for interval arithmetic extension in AI lang

This document outlines a minimal extension to add interval arithmetic support inside AI lang numerics for CIOS version 0.99.0. The change targets the numerics rigor gap by replacing scalar float paths with bounded interval types that track lower and upper bounds during forward passes. All work remains restricted to paper or testnet environments with no mainnet access, no wallet keys, and no live orders permitted at any stage.

Implementation uses the cios-model chain with ordered fallbacks: gemini first, then groq, openrouter, and local only on final failure. The extension adds interval addition, multiplication, and comparison primitives directly in the target language runtime. New unit tests must exercise these operations and fail on the prior scalar-only code. Acceptance requires the logic to reside in the runtime source, not in comments or stubs, plus passing host gate checks and green CI output. Evidence consists of captured test logs together with the exact unified diff that introduced the interval handling. The spec limits scope to the smallest set of operators needed for existing fitness and regime modules.
