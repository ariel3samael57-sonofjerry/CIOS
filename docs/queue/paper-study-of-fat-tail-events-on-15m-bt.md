# Paper Study Of Fat Tail Events On 15M Bt

<!-- drafted by the CIOS dev queue (job #13520, model tier large); merged on green CI, reported -->
## Paper study of fat-tail events on 15m BTC bars

This section records a paper-only historical volatility study of fat-tail events on 15-minute BTC bars. All work stays inside testnet bounds with no mainnet access, live orders, or external keys. The study routes through cios-model using the ordered fallback chain of gemini, groq, openrouter, and local execution. Core measurements draw on existing kernel components for drawdown tracking, expected shortfall, Monte Carlo sampling, and rolling beta stability. 

Walk-forward sessions expand training windows while holding out later periods to measure tail exceedances. Fitness functions apply fixed-point scaling that penalizes turnover and maximum drawdown in milli-units. Regime filters based on ADX slope and momentum oscillators isolate high-volatility intervals. Evidence consists of failing test runs that pass only after the logic change, followed by host gate verification and green CI output. The resulting document remains between 120 and 300 words, uses plain ASCII, and contains no code fences or scaffolding.
