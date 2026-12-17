# Engres Draft Spec For Fixed Point Arithm

<!-- drafted by the CIOS dev queue (job #5208, model tier large); merged on green CI, reported -->
## ENGRES: Draft spec for fixed-point arithmetic in SEAL contracts

This draft defines fixed-point arithmetic capabilities for SEAL contracts in the ENGRES framework. The design applies only to paper and testnet settings. It supplies bounded integer scaling for calculations that must remain deterministic on freestanding C11 kernels without floating-point units.

Dimensional checks from the ENGRES module enforce unit consistency during contract evaluation. Scaling factors stay constant across operations to prevent drift. All results undergo overflow guards and sign preservation rules before return to the caller.

The specification requires additive file updates only. Changes must pass CI before merge and avoid any secret material. Model fallback order follows cios-model then gemini, groq, openrouter, and local when needed. Generation prefers the smallest complete solution that meets stated requirements on the first pass.

Test coverage uses existing walk-forward and Monte Carlo stubs to confirm numerical stability. No mainnet paths or live execution hooks appear in the document.
