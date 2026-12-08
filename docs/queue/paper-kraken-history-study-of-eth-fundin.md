# Paper Kraken History Study Of Eth Fundin

<!-- drafted by the CIOS dev queue (job #4665, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of ETH funding rate impact

This section describes a paper-only examination of ETH funding rate effects drawn from public 2025-2026 records. Analysis relies on the existing paper kraken harness and its 30-day rolling window logic. All processing occurs through cios-model with the ordered fallback of gemini, groq, openrouter, and local execution. The work stays inside test environments and uses only simulated data flows. Correlation checks between rate changes and price behavior are performed via established backtest routines. Risk metrics follow the paper risk and fitness modules already present in the kernel sources. Results remain confined to documentation and internal test vectors. Updates support future paper simulations without altering core drivers or allocators. Validation follows the single successful test_vectors precedent for outcome tracking.
