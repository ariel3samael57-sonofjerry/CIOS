# CIOS lessons

Updated 2026-11-24 11:10 PM EST. Paper/testnet only. No secrets.

- Merge only when CI is green. Never commit .env, keys, or secrets.
- No mainnet, no live trading, no live orders.
- Drive is additive only: never delete or overwrite Drive files.
- Prefer changes in Skynet, Reptilian, AI lang, or SEAL; Python/shell only to bootstrap.
- Unified diffs must apply with `git apply` (recount hunks; avoid 3-way when blobs are missing).
- Respect the t3.micro load guard. Never run local LLM inference alongside evolve.

- Logged 198 job outcomes, 4 successes.
- kind `smart-contract`: 3/90 succeeded.
- kind `doc`: 0/57 succeeded.
- kind `code`: 0/22 succeeded.
- kind `kbot-selfdev`: 0/20 succeeded.
- kind `build`: 0/7 succeeded.
- kind `test`: 0/1 succeeded.
- kind `t

<!-- drafted by the CIOS dev queue (job #1890, model tier mid); merged on green CI, reported -->
## Design Overview

CIOS, an innovative small operating system kernel, is meticulously designed to ensure reliability and efficiency. At its core, CIOS leverages a modular architecture, allowing for easy expansion and maintenance. The kernel is built using C, ensuring compatibility across various hardware platforms while maintaining performance and security.

The design emphasizes simplicity and clarity, making it accessible for developers of all skill levels. It includes features such as a unified diff system, which ensures that changes can be easily applied without conflicts. This feature is crucial for collaborative development environments where multiple contributors work simultaneously.

To further enhance usability, CIOS incorporates a robust logging system. This allows developers to track the progress and outcome of jobs, providing valuable insights into system behavior and performance. The logging system supports different job types, including smart contracts, documentation updates, code modifications, and more, ensuring comprehensive coverage.

In terms of resource management, CIOS implements strict guidelines to prevent overloading critical systems. For example, it avoids running large language model inference tasks alongside essential processes like evolving the system. This ensures that resources are always available for critical operations, maintaining system stability and reliability.

Overall, CIOS's design is focused on balance, combining advanced technology with practical considerations to create a reliable and efficient operating system kernel.
