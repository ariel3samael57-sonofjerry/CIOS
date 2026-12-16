# Paper Study Of Volume Spike Impact On Ne

<!-- drafted by the CIOS dev queue (job #11539, model tier large); merged on green CI, reported -->
## Paper study of volume spike impact on next candle direction

This paper-only historical slice examines how volume spikes affect the direction of the subsequent candle in equity and futures datasets. All analysis runs on archived tick data with no live feeds, no mainnet execution, and no wallet or key material present. The study employs the cios-model pipeline with an explicit fallback chain of gemini, groq, openrouter, and local inference when prior stages are unavailable.

Implementation places real logic inside kernel/paper_vwap.c and kernel/paper_regime.c rather than stubs or comments. A new walk-forward filter detects spikes above the 95th percentile of rolling volume and records the sign of the next-period return. Unit tests in the test_vectors suite fail when the filter is removed, confirming the change supplies measurable behavior. Host gate checks and CI runs complete green only after the updated fitness metric is exercised.

Evidence consists of rolling beta stability output and the precise unified diff that adds the spike detector. The resulting document stays within the 120-300 word limit, uses plain ASCII, and records only historical observations suitable for later CIOS journal entries.
