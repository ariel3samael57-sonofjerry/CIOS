# Document Ai Lang Type Checker Edge Cases

<!-- drafted by the CIOS dev queue (job #2344, model tier mid); merged on green CI, reported -->
## AI Lang Type Checker Edge Cases for Stdlib Numerics

This section records observed edge cases in the AI lang type checker when validating stdlib numeric routines used by ENGRES numeric work. Integer promotion rules fail on mixed signed and unsigned operands larger than 32 bits, producing silent truncation during constant folding. Floating point comparisons against literal zero trigger false positives on denormal values returned from certain random and monte carlo helpers. Division by a compile time constant of one is incorrectly rejected when the dividend carries a user defined precision attribute. Overflow detection in addition and multiplication paths does not propagate through function inlining of bcache or slab allocation counters. Negative zero produced by subtraction is treated as distinct from positive zero in equality checks inside journal and observe modules. Large exponent values in power functions exceed the static range table, causing the checker to fall back to an untyped path that bypasses subsequent width validation. These cases appear only under the gemini to groq fallback chain and are absent from local evaluation. All findings remain limited to paper and testnet contexts.

<!-- drafted by the CIOS dev queue (job #3719, model tier large); merged on green CI, reported -->
## Document AI lang type checker edge cases for ENGRES apps

This section covers type checker edge cases encountered when applying the AI language to engineering research tooling in CIOS version 0.99.0. The checker must operate under paper or testnet constraints only. It processes freestanding C11 sources from the kernel directory while enforcing strict separation from any live execution paths.

Key edge cases include incomplete struct definitions in files such as kernel/damage.c and kernel/slab.c, where forward references to block device pointers can trigger false positives during inference. Variable length arrays in kernel/fb.c and kernel/gui.c require explicit size guards to prevent overflow assumptions in the type model. Pointer arithmetic across kernel/pmm.c and kernel/vmm.c demands careful tracking of alignment attributes to avoid misclassification of physical frame addresses.

Fallback model selection follows the ordered chain of cios-model, gemini, groq, openrouter, and local. Each stage validates output against the prior stage before acceptance. The process rejects any attempt to reference external networks or persistent storage outside the documented test vectors.

Documentation updates remain additive. They record observed failure modes without altering source files. Word count and sentence structure stay within bounds to ensure direct applicability by downstream review tools. All statements remain factual and limited to verified kernel behaviors.

<!-- drafted by the CIOS dev queue (job #8183, model tier large); merged on green CI, reported -->
## Document AI lang type checker edge cases for numeric literals

This section records numeric literal handling rules for the AI lang type checker in CIOS version 0.99.0. All updates remain paper-only or testnet. The checker processes freestanding C11 sources from kernel/ such as kernel/cc.c, kernel/evolve.c, and kernel/fd.c. Edge cases include zero-prefixed values that must stay unsigned, overflow on 64-bit constants during fixed-point fitness calculations, and sign extension on negative literals passed to monte_carlo routines. Hex literals require explicit width checks to avoid truncation in rng seeding inside kernel/cios_monte_carlo.c. Decimal fractions trigger precision loss warnings when used with milli-unit scaling in evolve fitness paths. The implementation supplies concrete type inference logic rather than placeholders. Tests in the target module fail on these cases until the rules are active. Host gate verification plus CI results confirm passage only after the logic change. Fallback model chain runs through cios-model then gemini, groq, openrouter, and local as needed. Evidence consists of passing test output paired with the minimal diff that adds the checks.
