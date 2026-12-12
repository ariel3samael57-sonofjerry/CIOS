# Paper Kraken Implement Volume Weighted A

<!-- drafted by the CIOS dev queue (job #8352, model tier large); merged on green CI, reported -->
## Paper Kraken: Implement volume-weighted average price study on BTC/USDT

This section records the plan for a paper-only historical analysis of volume-weighted average price on BTC/USDT pairs. All work stays within test vectors and replay data. No mainnet access, live orders, or external keys are used at any stage. The study runs through cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution when prior providers are unavailable.

The target file receives concrete calculation logic that computes VWAP from timestamped price and volume arrays. Existing tests must fail before the change and pass after. A host gate check confirms the updated module before any merge. Evidence consists of the failing test output, the passing test output after the edit, and the exact unified diff that produced the result.

The implementation follows additive drive rules and keeps every token minimal. Only the required arithmetic and array handling are added. No scaffolding or placeholder comments remain in the final state. The change is considered complete only after the host gate and CI both report green.
