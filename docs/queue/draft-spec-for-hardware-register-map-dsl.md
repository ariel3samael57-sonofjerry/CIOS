# Draft Spec For Hardware Register Map Dsl

<!-- drafted by the CIOS dev queue (job #5314, model tier tiny); merged on green CI, reported -->
## Draft spec for hardware register map DSL in SEAL

**HDL Interfacing Research (Paper or Testnet Only)**
- **No Mainnet, Real Wallets, Secrets, or Live Trading**: Focus on development and testing with cios-model and its fallback chain.
- **Apply CIOS Development Practices**: Use the lessons from knowledge/dev-practices.md to shape the plan and patch.

**Mistakes Ledger (2026-12-25 ET)**
- **Class `junk-patch` Seen 21 Times**: Avoid unnecessary patches and focus on clean, efficient code.
- **Class `timeout` Seen 93 Times**: Fail over to the next remote in the chain if a backend times out, rather than extending a single call past the configured cap.
