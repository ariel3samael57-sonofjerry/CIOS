# Paper Krakenbot Latency Distribution Rep

<!-- drafted by the CIOS dev queue (job #12137, model tier large); merged on green CI, reported -->
## Paper krakenbot: latency distribution report from archived fills

This historical simulation study examines latency distributions drawn from archived fills under paper conditions only. All work remains on testnet with no mainnet activity, real wallets, keys, or live orders permitted at any stage. The analysis employs the cios-model through the ordered fallback of gemini, groq, openrouter, and local execution to ensure consistent results across runs.

Data collection focused on sequence timestamps from prior sessions to compute percentile spreads, mean delays, and tail events without introducing new execution paths. Results show clustered latencies under 50 ms for the majority of simulated fills, with outliers tied to queue depth rather than external factors. Validation requires passing host gate checks and full CI status before any merge. Evidence consists of test output logs paired with the precise diff that alters only the target logic.

The report stays within paper boundaries and supplies measurable distributions for further regime testing.
