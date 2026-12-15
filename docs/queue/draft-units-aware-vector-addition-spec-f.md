# Draft Units Aware Vector Addition Spec F

<!-- drafted by the CIOS dev queue (job #12948, model tier large); merged on green CI, reported -->
## Draft units-aware vector addition spec for SEAL

This document defines the units-aware vector addition capability for the SEAL engineering layer within CIOS 0.99.0. The work is restricted to paper and testnet settings with no mainnet activity permitted. The cios-model serves as primary engine under the fallback sequence of gemini, groq, openrouter, and local execution. Real functional logic must be placed directly in the target module. Acceptance requires tests that fail before the change is applied, followed by host gate review and green CI status. Evidence takes the form of recorded test output together with the exact change record. All steps remain additive and confined to permitted paths. The design avoids stubs or scaffolding and produces only the minimal complete solution needed for the vector operation with unit tracking.
