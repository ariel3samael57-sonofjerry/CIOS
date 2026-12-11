# Generate Paper Only Regime Switch Freque

<!-- drafted by the CIOS dev queue (job #7398, model tier large); merged on green CI, reported -->
## Generate paper-only regime-switch frequency report

This section describes generation of a regime-switch frequency report restricted to paper and testnet use. The report analyzes ADX and EMA transitions drawn from public tick data only. All processing stays inside simulated environments with no access to live markets, real assets, or external accounts. Execution begins with the cios-model and applies the ordered fallback chain of gemini, groq, openrouter, and local instance when required. The target module contains complete working logic rather than placeholders or comments, so that relevant tests fail until the change is present. Completion occurs only after the host gate passes and continuous integration reports green status. Evidence consists of the test run output together with the exact modification that produced the result. The workflow remains additive and limited to the minimum set of steps needed for a usable report.
