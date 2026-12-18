# Paper Study Of Gap Fill Probability On M

<!-- drafted by the CIOS dev queue (job #16268, model tier large); merged on green CI, reported -->
## Paper study of gap-fill probability on major pairs 2025-2026

This document outlines a paper-only study of gap-fill probability for major currency pairs during the 2025-2026 period. The analysis operates strictly within the CIOS kernel environment, utilizing the cios-model with a defined fallback chain: gemini, then groq, then openrouter, then local. No mainnet access, real wallets, or live trading keys are involved. All data processing occurs in a testnet or simulated context to ensure safety and reproducibility.

The study focuses on identifying statistical patterns in overnight and weekend gaps. It calculates the frequency with which these gaps are fully or partially filled within subsequent trading sessions. The implementation requires real logic in the target kernel modules, avoiding stubs or comment-only scaffolding. Specific attention is paid to the walkforward validation methods available in the kernel, such as those found in walkforward.c and test_walkforward.c, to ensure the statistical findings are robust against overfitting.

Acceptance criteria for this study include passing tests that fail without the new analytical logic. The host gate must confirm the integrity of the changes, and CI must remain green. Evidence of success consists of test output logs and the unified diff showing the implementation. The diff must apply cleanly using git apply, adhering to strict patch format rules. This approach ensures that the statistical insights are derived from verifiable, deterministic code rather than external, untrusted data sources. The goal is to provide a reliable, kernel-native method for assessing gap-fill risk without exposing the system to live market volatility or security risks.
