# Generate Equity Curve Statistics Report 

<!-- drafted by the CIOS dev queue (job #7634, model tier large); merged on green CI, reported -->
## Generate equity curve statistics report for paper candidates

The report produces equity curve statistics exclusively for paper candidates under testnet conditions. It relies on cios-model with the ordered fallback chain of gemini, groq, openrouter, and local execution. All operations remain confined to simulated environments with no mainnet access, real wallets, keys, or live trading.

Implementation places functional logic directly in the target file rather than stubs or comments. Tests must fail in the absence of the change and pass only after the update. The host gate runs first, followed by full CI verification that must complete green before any merge. Evidence consists of captured test output together with the exact unified diff that introduced the logic.

The process follows additive file handling and requires every token and line to serve a verified purpose. Changes stay minimal and apply cleanly without three-way merges. Only verified paper metrics such as drawdown, profit factor, and regime stability appear in the final output.
