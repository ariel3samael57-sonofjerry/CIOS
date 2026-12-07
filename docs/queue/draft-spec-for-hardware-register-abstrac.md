# Draft Spec For Hardware Register Abstrac

<!-- drafted by the CIOS dev queue (job #3153, model tier large); merged on green CI, reported -->
## Draft spec for hardware register abstraction in CIOS languages

This section defines a minimal hardware register abstraction for CIOS kernel drivers. The design targets freestanding C11 sources in kernel/ and supports only paper or testnet environments. No mainnet activity, live wallets, keys, or external services are permitted. The abstraction provides typed access to MMIO regions, port I/O, and PCI configuration space while remaining portable across x86_64, aarch64, and riscv64.

Core rules require explicit size and alignment declarations for every register. Access functions must be implemented via existing low-level primitives already present in pci.c, lapic.c, and virtio drivers. All operations stay within the documented bounds of each device model. Fallback model selection follows the chain gemini then groq then openrouter then local, ensuring no direct hardware calls occur outside controlled test harnesses.

The specification limits side effects to observable register reads and writes only. No persistent state or external network actions are introduced. Documentation must remain under 300 words, use plain ASCII, and avoid any fenced examples. Changes are additive and must pass CI before merge. This keeps the interface small, testable, and aligned with current kernel practice.
