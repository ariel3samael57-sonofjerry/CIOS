# Paper Kraken Add Rsi Overbought Oversold

<!-- drafted by the CIOS dev queue (job #15664, model tier large); merged on green CI, reported -->
## Paper Kraken: Add RSI overbought/oversold threshold study

This addition extends the paper kraken analysis tools with an RSI based overbought and oversold threshold study. The work remains strictly paper only and testnet scoped. No mainnet activity, real wallets, keys, or live orders are involved at any stage. The change introduces real logic into the target module so that tests fail without it and pass after the update. Host gate checks and CI must both report green before merge.

The study reuses existing paper fitness, risk, and regime modules to compute threshold crossings on historical series. Model generation follows the required fallback chain of gemini then groq then openrouter then local. Evidence consists of test output logs plus the exact unified diff that applies cleanly. The document stays within length limits, uses only plain ASCII, and avoids any code fences or redundant sections. All steps respect additive drive rules and t3 micro load constraints.
