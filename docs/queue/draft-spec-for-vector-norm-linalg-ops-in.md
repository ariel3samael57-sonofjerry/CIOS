# Draft Spec For Vector Norm Linalg Ops In

<!-- drafted by the CIOS dev queue (job #8117, model tier large); merged on green CI, reported -->
## Draft spec for vector norm + linalg ops in Skynet

This paper-only research document outlines minimal additions for vector norm calculations and basic linear algebra support inside Skynet components. The work targets kernel/evolve.c and related fitness modules to improve fixed-point stability checks during regime detection and multi-objective scoring. All operations remain confined to test vectors and simulated data streams. No external services or live execution paths are involved.

The spec requires real arithmetic logic rather than placeholders. Acceptance depends on host gate verification plus CI results that demonstrate failing tests before the update and passing results after. Evidence consists of captured test output paired with the exact diff that introduced the functions. Fallback model chain uses cios-model first, followed by gemini, groq, openrouter, and local only if prior steps return errors.

Changes stay additive. Existing call sites receive no alterations until new tests confirm behavior. Word count and formatting follow documented constraints to avoid junk classification. Mid-path verification occurs before any expansion.
