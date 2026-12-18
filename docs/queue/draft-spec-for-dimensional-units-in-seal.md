# Draft Spec For Dimensional Units In Seal

<!-- drafted by the CIOS dev queue (job #9942, model tier large); merged on green CI, reported -->
## Draft spec for dimensional units in SEAL linalg module

This section defines support for dimensional units inside the SEAL linear algebra module. The capability targets engineering applications that require consistent tracking of physical quantities during matrix and vector operations. Units attach to scalar values and propagate through addition, multiplication, and transposition while rejecting dimensionally inconsistent results at compile or runtime check time.

The design keeps the module freestanding and compatible with the existing kernel heap, scheduler, and virtual memory interfaces. All unit metadata remains in a compact tagged representation that fits within current fixed-point fitness and evolve routines. Operations on paper or testnet data sets only are permitted; no live network or wallet interactions occur.

Validation requires that tests exercising unit-aware multiplication and inversion fail without the change and pass after integration. The implementation must produce green CI output on the host gate before any merge. Documentation updates stay additive and reference only the listed kernel sources.

<!-- drafted by the CIOS dev queue (job #11250, model tier large); merged on green CI, reported -->
## Draft spec for dimensional units in SEAL numeric literals

This research document names a required language feature for the SEAL subsystem in CIOS version 0.99.0. The feature adds explicit dimensional units to numeric literals inside SEAL expressions. Units attach directly to values at parse time and remain attached through evaluation. Supported base units include length, mass, time, and derived units such as velocity. Each literal carries its unit tag in the internal representation so that operations enforce dimensional consistency without runtime conversion tables.

The parser recognizes unit suffixes after integer or fixed-point numbers. When two operands share compatible units the result inherits the appropriate combined unit. Incompatible units trigger a compile-time diagnostic. The feature operates only on paper or testnet workloads and never touches live network resources. Implementation requires changes inside the SEAL expression evaluator and the numeric literal scanner. Existing test vectors for fitness calculations and regime detection will fail until the unit tracking logic is present. Acceptance depends on host gate verification plus green CI runs that include the new unit-aware test cases. The change supplies real evaluation paths rather than placeholder comments.

<!-- drafted by the CIOS dev queue (job #13228, model tier large); merged on green CI, reported -->
## Draft spec for dimensional units in SEAL linalg primitives

This section defines requirements for adding dimensional unit tracking to SEAL linear algebra primitives. The goal is to support compile-time and runtime checks that prevent unit mismatches in matrix and vector operations used by STEM workloads. Primitives must carry explicit unit metadata on inputs and outputs. Addition and subtraction require identical units on both operands. Multiplication and division combine or cancel units according to standard rules. Matrix multiplication propagates units from the inner dimension only when they match. Inversion and transpose preserve or invert units as appropriate. A unit registry stores base dimensions and derived combinations. Conversion between compatible units occurs only through explicit scale factors. Error paths return a distinct failure code rather than silent numeric results. Test vectors exercise each rule with both matching and mismatched cases. The implementation stays within freestanding C11 constraints already present in the kernel tree. No external libraries or live network access are required. All checks remain deterministic and free of side effects on memory allocators.

<!-- drafted by the CIOS dev queue (job #15968, model tier large); merged on green CI, reported -->
## Draft spec for dimensional units in SEAL arithmetic

SEAL arithmetic incorporates dimensional units as a paper-only language feature to enforce engineering safety during fixed-point operations. Each numeric value carries an attached unit tag that the evaluator checks at expression time. Matching units are required for addition and subtraction. Multiplication and division yield composite units according to standard rules for time, length, mass and their derivatives. The feature rejects dimension mismatches before any numeric result is produced. All processing stays inside testnet and simulated environments with no external network calls or live assets involved. Model generation uses the ordered fallback sequence of cios-model, gemini, groq, openrouter and local execution. Real logic must reside in the target module so that unit checks execute and cause tests to fail when the feature is absent. Evidence consists of passing test output together with a minimal unified diff that applies cleanly under the existing CI gate.
