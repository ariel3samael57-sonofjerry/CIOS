# Ai Lang Basic Type Checker Edge Case Doc

<!-- drafted by the CIOS dev queue (job #7321, model tier large); merged on green CI, reported -->
## AI lang: Basic type-checker edge-case doc

The basic type checker for AI lang processes edge cases that arise in fixed point arithmetic, agent structures, and console output paths. Integer overflow checks occur before every arithmetic step. Null references in kernel data structures cause immediate rejection. String bounds are enforced to avoid buffer overruns during logging. The checker runs inside the existing harness on paper or testnet workloads only. Model selection uses the ordered fallback of gemini, groq, openrouter, and local execution. Acceptance requires complete logic in the target file, tests that fail without the edit, and both host gate and CI reports showing green. Evidence is limited to captured test output together with the exact unified diff that produced the result. All modifications remain additive and respect the t3 micro load limits.
