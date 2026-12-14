# Paper Study Of Weekend Effect On Usdt Pa

<!-- drafted by the CIOS dev queue (job #11259, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on USDT pair returns 2025-2026

This section records a paper-only examination of archived price data for USDT trading pairs across 2025-2026. All work stays inside testnet boundaries with no mainnet access, live orders, or external keys. The analysis runs through cios-model using the ordered fallback chain of gemini, then groq, then openrouter, and local execution last. Return series are partitioned by weekday versus weekend intervals to measure average differences and volatility shifts. Supporting kernel modules supply the required statistical helpers and data loaders. Tests exercise the full computation path and fail when the core logic is absent. Host gate verification plus green CI status are required before any merge. Evidence consists of passing test output together with the minimal unified diff that introduced the weekend separation routine.
