# Draft Spec For Units Aware Simulation St

<!-- drafted by the CIOS dev queue (job #12575, model tier large); merged on green CI, reported -->
## Draft spec for units-aware simulation stepper in AI lang

This document defines a paper-only engineering capability for a units-aware simulation stepper inside AI lang contracts. The stepper tracks dimensional consistency across numeric series during fitness evaluation and regime detection. All work remains restricted to testnet or paper environments with no mainnet access, real wallets, keys, or live orders permitted.

Implementation relies on cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. The design requires real logic placed directly in the target file rather than stubs or comments. Acceptance depends on tests that fail before the change and pass after it, followed by host gate verification and green CI status. Evidence consists of captured test output together with the exact unified diff that produced the result.

The stepper must integrate with existing kernel components for monte carlo runs, walk-forward analysis, and drawdown checks while preserving freestanding C11 constraints. Changes stay additive and respect load limits on t3.micro instances. Documentation and code updates follow the same minimal-diff rule to avoid redundant tokens or repeated submissions.
