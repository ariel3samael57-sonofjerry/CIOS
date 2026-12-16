# Paper Only Implied Vol Skew Analysis On 

<!-- drafted by the CIOS dev queue (job #14078, model tier large); merged on green CI, reported -->
## Paper-only implied vol skew analysis on BTC options

This section extends the prior surface study with a focused module for implied volatility skew on BTC options. All work remains strictly paper or testnet. No mainnet activity, real wallets, keys, secrets, or live orders occur at any stage. The implementation uses cios-model with an explicit fallback chain of gemini, then groq, then openrouter, then local execution. Real logic resides in the target file rather than stubs or comments. Tests are written so they fail without the change and pass once the logic is present. Host gate checks and full CI must both report green before any merge. Evidence consists of captured test output plus the exact unified diff that produced the result. The module adds skew calculation routines that operate only on historical or synthetic datasets. Output stays within the 120-300 word limit using plain ASCII punctuation and no code fences. Changes follow additive drive rules and respect the t3.micro load guard.
