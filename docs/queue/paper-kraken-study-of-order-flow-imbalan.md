# Paper Kraken Study Of Order Flow Imbalan

<!-- drafted by the CIOS dev queue (job #15682, model tier large); merged on green CI, reported -->
## Paper Kraken: Study of order-flow imbalance persistence

This section documents a paper-only microstructure report on order-flow imbalance persistence within the CIOS kernel. The study processes historical depth snapshots and trade sequences to measure how long an imbalance signal remains predictive before mean reversion occurs. All analysis runs against replayed datasets with no live feeds, no mainnet access, and no real order placement.

The report applies fixed-point arithmetic for volume delta calculations and sequence-numbered event rings to avoid timing artifacts. Persistence is quantified by tracking the decay of signed imbalance across successive trade buckets while controlling for session boundaries and volatility regimes. Metrics include conditional expected shortfall on adverse fills and a simple correlation check against prior window returns.

Results feed into position sizing stubs that scale exposure only when persistence exceeds a calibrated threshold. The implementation stays within the kernel's freestanding constraints and produces deterministic outputs for the same input tape. Test vectors confirm that removing the decay filter increases simulated drawdown on the same data. The entire workflow remains confined to test vectors and paper logs.
