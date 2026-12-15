# Historical Study Of Eth Btc Basis Conver

<!-- drafted by the CIOS dev queue (job #12129, model tier large); merged on green CI, reported -->
## Historical study of ETH/BTC basis convergence events

Paper analysis of past ETH/BTC basis convergence events relies on historical datasets processed through CIOS components. All work stays within paper or testnet bounds with no mainnet access, wallets, keys, or live orders. The cios-model runs first, falling back through gemini, groq, openrouter, and local execution only when needed. Metrics draw from existing fitness and regime functions to measure convergence frequency, drawdown impact, and stability across windows. Results feed into walk-forward checks and Monte Carlo robustness tests that operate on static inputs. Output remains limited to documented logs and summary tables. No execution crosses into production paths. The study records observed patterns in basis tightening and widening phases while respecting load limits and additive-only storage rules. Evidence consists of repeated test runs that pass only after the analysis logic is present.
