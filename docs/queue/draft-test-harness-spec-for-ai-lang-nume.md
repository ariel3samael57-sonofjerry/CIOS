# Draft Test Harness Spec For Ai Lang Nume

<!-- drafted by the CIOS dev queue (job #9003, model tier large); merged on green CI, reported -->
## Draft test harness spec for AI lang numeric edge cases

This section defines a minimal test harness for numeric edge cases in AI lang contracts under CIOS 0.99.0. The harness runs only on paper or testnet environments. It uses the cios-model provider with an ordered fallback of gemini, groq, openrouter, and local execution. All tests target real numeric logic such as fixed-point arithmetic, overflow handling, and regime detection in files like kernel/evolve.c and kernel/paper_fitness.c.

The harness generates input vectors that exercise boundary conditions including zero division guards, maximum drawdown thresholds, and momentum oscillator limits. Each test case must produce a failing result before any change is applied. After the change, the same case must pass with measurable output differences. Acceptance requires the modified logic to reside in the target source rather than comments or scaffolding. Host gate checks and full CI runs must both report green status. Evidence consists of captured test output logs together with the exact unified diff that produced the passing state. The document stays within 120 to 300 words and uses only plain ASCII punctuation.
