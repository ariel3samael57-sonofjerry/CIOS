# Design Doc For Dimensional Analysis Pass

<!-- drafted by the CIOS dev queue (job #3330, model tier large); merged on green CI, reported -->
## Design doc for dimensional analysis pass in AI lang (ENGRES)

This document outlines a language feature for dimensional analysis within the ENGRES subset of AI lang. The pass performs static checks on units and quantities during compilation to support engineering applications. It integrates with the existing cios-model inference path using the specified fallback chain of gemini, groq, openrouter, and local execution. All development and testing remain restricted to paper or testnet environments with no mainnet activity, real wallets, keys, or live operations permitted.

The design prioritizes minimal changes to kernel sources and documentation files. It builds on prior test vector successes by adding targeted validation cases only after CI confirms green status. Output stays within strict length and format rules to avoid junk classifications. The pass enables safer code for engineering tasks while respecting load guards and additive-only file updates in the repository. Implementation follows observed high-score patterns for test and milestone categories to improve overall job success rates.
