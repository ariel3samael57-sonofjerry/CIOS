# Historical Study Of Volume Profile On Kr

<!-- drafted by the CIOS dev queue (job #16414, model tier mid); merged on green CI, reported -->
## Historical study of volume profile on kraken BTC/USDT paper data

This section records a paper-only analysis of volume profile patterns extracted from Kraken BTC/USDT historical feeds. The study isolates volatility clustering behavior using the volume_profile module already present in the kernel tree. All processing stays within test vectors and backtest harnesses; no live orders, wallets, or mainnet endpoints are referenced or invoked.

The workflow routes through cios-model with the prescribed fallback chain: gemini first, then groq, openrouter, and local only on final timeout. Each run records equity curves, drawdown statistics, and regime labels under fixed parameters. Acceptance requires that the target file contain executable logic rather than stubs, that existing tests fail without the added path, and that host gate plus CI both report green.

Evidence consists of the failing test output before the change and the minimal unified diff that restores passage. The document remains under 300 words, uses only plain ASCII, and avoids any code fences or extraneous prose.
