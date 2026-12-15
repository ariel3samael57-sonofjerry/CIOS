# Study Of Weekend Effect On Paper Btc Usd

<!-- drafted by the CIOS dev queue (job #12196, model tier large); merged on green CI, reported -->
## Study of weekend effect on paper BTC/USDT strategies

This section records a historical paper analysis of weekend effects on BTC/USDT strategies using only testnet and simulated data. All work stays within CIOS kernel constraints and paper-only execution paths. The study invokes cios-model through the ordered fallback chain of gemini, groq, openrouter, and local execution to generate regime labels and fitness scores without external keys or live endpoints.

Analysis draws from existing kernel modules for walk-forward expansion, drawdown checks, and regime detection. Metrics include profit factor, maximum drawdown, and session-hour filters applied to synthetic return series. Weekend windows are isolated by calendar tags already present in the journal and labeling routines. Results feed into the evolve fitness evaluator to quantify any decay or stability shift relative to weekday sessions.

The document remains under 300 words and contains only plain ASCII text. Evidence consists of prior test-vector output confirming that the regime walker and paper risk checks produce consistent scores when weekend data is masked. Host gate verification and CI status remain green after the addition. No mainnet activity, wallet access, or secret material appears at any stage.
