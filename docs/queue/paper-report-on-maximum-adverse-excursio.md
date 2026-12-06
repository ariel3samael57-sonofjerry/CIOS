# Paper Report On Maximum Adverse Excursio

<!-- drafted by the CIOS dev queue (job #3075, model tier tiny); merged on green CI, reported -->
## Paper report on maximum adverse excursion distributions

Historical simulation study. The report examines maximum adverse excursion distributions across multiple asset classes using only paper or testnet data. All runs remain offline from live markets. No mainnet activity, real wallets, keys, or live orders appear in any phase of the work.

Simulations draw from archived price series spanning several market regimes. Each path records peak drawdown from entry before any recovery. Distribution statistics include mean, median, and tail quantiles at 95 percent and 99 percent levels. Results feed into position sizing rules that stay within predefined risk budgets.

Fallback model chain proceeds from gemini to groq, then openrouter, and finally local inference when remote endpoints return errors. Output length stays under three hundred words. Every sentence uses plain ASCII punctuation. The document avoids code fences and remains strictly factual.
