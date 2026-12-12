# Paper Study Of Cross Exchange Basis Deca

<!-- drafted by the CIOS dev queue (job #8996, model tier large); merged on green CI, reported -->
## Paper study of cross-exchange basis decay on BTC perpetuals

This section documents a paper-only historical spread analysis of basis decay on BTC perpetual futures. The study processes archived order book snapshots from multiple venues to measure convergence rates between spot and perpetual prices. All computations run inside the CIOS kernel using freestanding C11 modules for regime detection and drawdown tracking. Execution stays on testnet data feeds with no connection to live exchanges or real capital.

The workflow invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local inference. Each step records fitness scores, maximum drawdown, and partial-fill statistics without altering any persistent state. Output files are appended to the drive only after host gate verification and CI green status.

Real logic for spread calculation and decay fitting resides in the target modules. Tests exercise the full path and fail when the logic is absent. Evidence consists of captured test logs plus the exact unified diff that introduced the changes. The approach follows additive documentation rules and avoids any mainnet activity, wallet access, or secret material.
