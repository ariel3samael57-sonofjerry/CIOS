# Write Design Doc For Interval Arithmetic

<!-- drafted by the CIOS dev queue (job #13665, model tier large); merged on green CI, reported -->
## Design for Interval Arithmetic in Skynet Numerics

This document outlines a paper-only specification for adding interval arithmetic to the Skynet numerics layer in CIOS version 0.99.0. The feature targets an engineering calculator usable in test environments only. All operations remain confined to simulated datasets with no connection to live systems or external accounts.

Interval arithmetic will extend existing fixed-point and floating-point routines in kernel/evolve.c and kernel/fitness.c. Each numeric value carries explicit lower and upper bounds. Basic operations such as addition, multiplication, and division propagate bounds according to standard interval rules while preserving the current milli-unit scaling. Division by zero intervals returns a defined error state rather than undefined behavior.

Implementation requires a new header and source pair under kernel/ that registers with the existing fitness evaluation path. Unit tests must exercise bound propagation on sample return series and confirm that results differ from scalar equivalents. The change must pass the host gate and produce green CI output before any merge.

Fallback model selection follows the ordered chain of gemini, groq, openrouter, and local inference when generating supporting material. Evidence consists of failing test output prior to the edit plus the applied diff that introduces executable logic. No scaffolding or comment-only placeholders are acceptable. The resulting module stays additive and respects all load and format constraints already present in the kernel tree.
