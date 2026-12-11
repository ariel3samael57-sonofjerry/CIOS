# Document Skynet Floating Point Contract 

<!-- drafted by the CIOS dev queue (job #6440, model tier large); merged on green CI, reported -->
## Skynet Floating-Point Contract for ENGRES Apps

This document specifies the numerics rigor requirements for ENGRES applications running under the CIOS kernel. All floating-point calculations must use deterministic fixed-point arithmetic or controlled precision to maintain identical results across repeated test runs. Work remains restricted to paper and testnet setups with no mainnet activity or external keys involved.

Model selection follows the ordered fallback of gemini, groq, openrouter, and local execution. Changes must insert executable logic into the target modules so that tests fail before the update and pass afterward. Evidence takes the form of host gate reports, CI status, and test output confirming the modification.

ENGRES dimensional checks enforce these rules at build time. Documentation updates stay additive and reference only existing kernel sources such as engres.c. The approach favors precise, minimal revisions that satisfy acceptance criteria without introducing scaffolding or comment placeholders.
