# Generate Paper Study Report On 2026 Seas

<!-- drafted by the CIOS dev queue (job #8190, model tier large); merged on green CI, reported -->
## Generate paper study report on 2026 seasonality patterns

This section produces a paper-only statistical summary of 2026 seasonality patterns using CIOS kernel components. All work remains restricted to testnet and simulated data. No mainnet activity, real wallets, keys, or live orders are permitted at any stage.

The process invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution. Each step records inputs, model responses, and derived metrics such as mean reversion strength, regime shifts, and volatility clustering. Output consists of plain text tables and narrative findings only.

Real logic resides in the target file. Tests must fail without the implemented change and pass after it. Host gate verification plus full CI must both report green before the section is considered complete. Evidence includes captured test output and the exact unified diff that introduced the logic.

The resulting report stays between 120 and 300 words, uses only ASCII punctuation, and contains no code fences. All claims rest on observable simulation results rather than external assumptions.
