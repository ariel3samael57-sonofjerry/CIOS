# Propose Package Layout For Future Cios R

<!-- drafted by the CIOS dev queue (job #2932, model tier large); merged on green CI, reported -->
## Propose package layout for future CIOS research-kit crate

The research-kit crate organizes future CIOS development around a modular structure that mirrors the existing kernel sources while supporting engineering application scaffolding. Core directories include kernel for freestanding C11 components such as acpi, virtio drivers, and memory managers, plus dedicated subtrees for filesystems like ext2, fat, and diskfs. Networking stacks occupy separate areas for ipv4, ipv6, tcp, udp, and dhcp modules. Research extensions add crates for paper backtesting, fitness evaluation, and monte carlo analysis, all restricted to testnet or simulated environments with no mainnet access, real wallets, keys, or live operations permitted.

Model integration follows a strict fallback chain beginning with cios-model, then gemini, groq, openrouter, and local execution only when prior options are unavailable. Documentation and validation files reside in dedicated doc and test subdirectories to enforce CI checks before any merge. The layout favors additive changes only, portable abstractions for multiple architectures, and minimal interfaces that avoid redundant code paths. This arrangement supports incremental evolution of the kernel while maintaining separation between production drivers and research utilities.
