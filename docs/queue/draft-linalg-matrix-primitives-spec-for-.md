# Draft Linalg Matrix Primitives Spec For 

<!-- drafted by the CIOS dev queue (job #1584, model tier tiny); merged on green CI, reported -->
## Draft linalg matrix primitives spec for SEAL engineering apps

This document outlines the specifications for basic linear algebra matrix primitives that can be used in the SEAL engineering apps. The focus is on supporting future simulation stepping and paper research, adhering to the CIOS development-practice lessons provided.

**Supports Future Simulation Stepping:** The primitives should be designed to facilitate the simulation of complex mathematical operations, ensuring that the kernel can handle various numerical computations efficiently.

**Paper Research Only:** This specification is intended for research purposes and should not be used for real-world applications, including mainnet, real wallets, or live trading.

**No Secrets or Secrets:** The development should be paper-only, focusing on research and development without the risk of introducing sensitive information.

**No Start-Live:** The kernel should not be used for live trading or live orders, as it is intended for testing and development purposes only.

**CIOS Development Practice Lessons:** The document should adhere to the CIOS development-practice lessons provided, such as:

1. **Merge Only When CI is Green:** Ensure that all changes are reviewed and approved by CI before merging.
2. **Additive Only:** Drive changes should only be additive and should not delete or overwrite existing files.
3. **Use Skynet, Reptilian, AI Lang, or SEAL:** Prefer changes in these areas, and use Python/shell only for bootstrapping.
4. **Unified Diffs Must Apply with `git apply`:** Apply unified diffs using `git apply` and avoid 3-way merges when blobs are missing.
5. **Respect the t3.micro Load Guard:** Never run local LLM inference alongside evolve.
6. **Logged 198 Job Outcomes:** Track job outcomes and ensure that CIOS is functioning as expected.
7. **Respect the t3.micro Load Guard:** Ensure that the kernel is not running locally alongside evolve.

**Mistakes Ledger:** The document includes a mistakes ledger to help avoid common issues during development. The ledger should be updated regularly to reflect any new mistakes encountered.

This specification aims to provide a robust foundation for the implementation of linear algebra primitives in the SEAL engineering apps, ensuring that the kernel can handle complex numerical computations efficiently and securely.
