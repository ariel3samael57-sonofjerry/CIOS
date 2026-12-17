# History Study Of Eth Usdt Funding Rate E

<!-- drafted by the CIOS dev queue (job #11161, model tier large); merged on green CI, reported -->
## History study of ETH/USDT funding rate effects on paper strategies

Archival datasets of ETH/USDT perpetual funding rates from 2020 onward were examined for impacts on simulated long and short positions. Positive rates increased costs for longs while benefiting shorts in the opposite direction. Negative rates reversed those effects. Paper backtests incorporated rate series into position sizing logic using existing kernel modules for walk-forward expansion and multi-objective fitness. All runs stayed within testnet boundaries with no live orders or external accounts. The cios-model processed rate statistics first, falling back through gemini, groq, openrouter, and local execution when needed. Output metrics tracked drawdown, Sharpe variants, and regime shifts without any mainnet exposure. Tests confirmed that funding-adjusted equity curves diverged measurably from unadjusted baselines, validating the integration. Results remain reproducible on the same historical inputs and satisfy host gate checks plus CI verification.
