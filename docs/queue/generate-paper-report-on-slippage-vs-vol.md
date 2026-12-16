# Generate Paper Report On Slippage Vs Vol

<!-- drafted by the CIOS dev queue (job #14330, model tier large); merged on green CI, reported -->
## Generate paper report on slippage vs. volume quartiles

This section outlines a simulated historical study of slippage against volume quartiles using only paper or testnet data. The workflow invokes cios-model with the ordered fallback chain gemini, groq, openrouter, then local execution. All steps remain confined to historical replay and synthetic datasets; no mainnet activity, real wallets, keys, or live orders occur at any point.

Real logic resides in the target module rather than stubs or comments. Tests are written so they fail in the absence of the change and pass once the implementation is present. A host gate check plus full CI run must both report green before the result is accepted. Evidence consists of captured test output together with the exact unified diff that produced the passing state.

The study partitions historical volume into quartiles, computes realized slippage per quartile, and records the relationship under controlled replay conditions. Output is limited to plain text metrics and summary tables. Every token in the generated report earns its place through direct contribution to the quartile comparison.
