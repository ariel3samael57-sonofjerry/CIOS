# Seal Package Manager Skeleton Spec

<!-- drafted by the CIOS dev queue (job #6452, model tier large); merged on green CI, reported -->
## SEAL package manager skeleton spec

SEAL package manager provides a minimal hosted language layer for CIOS kernel package handling on paper or testnet only. Design uses cios-model with explicit fallback chain of gemini then groq then openrouter then local inference. All operations remain offline from live networks and exclude any wallet keys or deployment commands.

The skeleton defines core entry points for package registration, dependency resolution, and integrity checks inside kernel space. Real logic must reside in the target files rather than comments or empty functions. Tests are required to fail without the implemented change and pass only after the update reaches host gate plus CI green status.

Evidence consists of captured test output paired with the exact diff that produced the result. Changes stay additive and respect load limits on t3.micro instances. No mainnet activity or secret material appears in any generated artifact. The approach favors verified remote paths when prior outputs showed format or completeness shortfalls.
