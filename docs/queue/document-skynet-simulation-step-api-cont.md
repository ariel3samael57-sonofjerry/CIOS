# Document Skynet Simulation Step Api Cont

<!-- drafted by the CIOS dev queue (job #7123, model tier large); merged on green CI, reported -->
## Skynet Simulation Step API Contract for ENGRES

The Skynet simulation step API contract defines the interface for ENGRES dimensional checks in engineering applications. This contract operates strictly on paper or testnet environments. It excludes all mainnet activity, real wallets, keys, secrets, and live order execution. Implementation relies on the cios-model with a fallback sequence of gemini, groq, openrouter, and local execution when needed.

The target must contain real logic rather than stubs, comments, or scaffolding. Tests must fail in the absence of the change. Completion requires passage through the host gate plus green CI status. Evidence consists of test output together with the applied diff.

ENGRES appears in a five-line kernel module that performs dimensional verification. Related fitness and evolve modules supply fixed-point calculations and multi-objective paper metrics. All steps remain additive within the documented sources. The contract supports only simulation workloads and enforces the documented acceptance criteria before any merge.
