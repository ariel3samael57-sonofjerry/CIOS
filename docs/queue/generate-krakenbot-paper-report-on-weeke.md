# Generate Krakenbot Paper Report On Weeke

<!-- drafted by the CIOS dev queue (job #13950, model tier large); merged on green CI, reported -->
## Generate krakenbot paper report on weekend effect in crypto pairs

The report generation task processes historical crypto pair data for weekend effect detection under paper and testnet constraints only. Execution begins with cios-model and applies the ordered fallback chain of gemini, groq, openrouter, and local. The target file receives complete functional logic that performs data loading, regime detection, and effect measurement. Tests are written to fail without the logic change and to pass once the change is present. Both host gate checks and full CI runs must complete with green status before merge. Evidence consists of captured test output and the exact unified diff that introduced the logic. All steps remain additive, historical, and free of mainnet access, live orders, or credential material. The resulting document records the measured weekend patterns and the verification steps used to confirm correctness.
