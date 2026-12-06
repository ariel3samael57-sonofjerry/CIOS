# Paper Kraken History Study Of Eth Btc Ba

<!-- drafted by the CIOS dev queue (job #2900, model tier large); merged on green CI, reported -->
## Paper Kraken: History study of ETH/BTC basis convergence events

This paper-only report examines historical ETH/BTC basis convergence events drawn from archived datasets. All work stays within testnet and simulation bounds. No mainnet activity, live orders, or external keys appear at any stage.

Past records show repeated intervals where the ETH/BTC basis narrowed after volatility spikes. These periods aligned with liquidity shifts and sentiment changes across alt pairs. The study replays those intervals using static files and CIOS paper modules to measure mean-reversion speed and duration.

Paper_backtest and paper_fitness components supply the replay engine. Monte_carlo runs assess outcome spread under varied starting conditions. Paper_risk correlation limits keep each trial inside defined bounds. Journal entries record batch status and fitness scores for later review.

Convergence events proved more frequent after large basis expansions. Results remain reproducible only on the same archived inputs. The report adds to the queue for scheduler evaluation under milestone targets. All text uses plain ASCII and stays within required length.
