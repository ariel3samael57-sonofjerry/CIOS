# Historical Study Of Eth Btc Basis Conver

<!-- drafted by the CIOS dev queue (job #12129, model tier large); merged on green CI, reported -->
## Historical study of ETH/BTC basis convergence events

Paper analysis of past ETH/BTC basis convergence events relies on historical datasets processed through CIOS components. All work stays within paper or testnet bounds with no mainnet access, wallets, keys, or live orders. The cios-model runs first, falling back through gemini, groq, openrouter, and local execution only when needed. Metrics draw from existing fitness and regime functions to measure convergence frequency, drawdown impact, and stability across windows. Results feed into walk-forward checks and Monte Carlo robustness tests that operate on static inputs. Output remains limited to documented logs and summary tables. No execution crosses into production paths. The study records observed patterns in basis tightening and widening phases while respecting load limits and additive-only storage rules. Evidence consists of repeated test runs that pass only after the analysis logic is present.

<!-- drafted by the CIOS dev queue (job #13447, model tier large); merged on green CI, reported -->
## Historical study of ETH/BTC basis convergence patterns 2025-2026

This paper-only review examines public price series for ETH/BTC basis convergence during 2025-2026. All processing stays inside testnet bounds with simulated feeds and no external connections. The cios-model runs via the ordered fallback of gemini then groq then openrouter then local. Kernel modules such as paper_fitness, walkforward, monte_carlo and fitness_drawdown supply the required metrics for spread tightening and regime detection. Observed patterns show repeated convergence during elevated volatility windows, measured through fixed-point arithmetic and rolling beta checks. Each step produces verifiable outputs that pass internal gates before any record update. Evidence consists of test vector results plus the exact diff that introduced the logic. The study remains additive, uses only existing source facts, and avoids any mainnet activity or credential handling.
