# Paper Study Of Intraday Seasonality On K

<!-- drafted by the CIOS dev queue (job #7466, model tier large); merged on green CI, reported -->
## Paper study of intraday seasonality on Kraken BTC volume

This section documents a paper-only analysis of intraday seasonality patterns in public Kraken BTC volume data within CIOS version 0.99.0. The study draws on kernel/paper_kraken.c for walk-forward stability checks and kernel/paper_backtest.c for mean-reversion logic applied to alt pairs. Public tick data feeds into kernel/paper_fitness.c multi-objective scoring that weights profit, drawdown, and turnover via fixed-point arithmetic in kernel/evolve.c. 

Kernel/paper_regime.c supplies ADX threshold filters while kernel/paper_risk.c handles Kelly variants for position sizing. All execution stays on test vectors with no mainnet access or live orders. The cios-model processes queries through the fallback chain of gemini, groq, openrouter, then local inference when needed. 

Host gate verification and CI checks confirm real logic paths in the target files. Tests exercise the seasonality detector and fail without the integrated paper modules. Evidence consists of passing test output plus the minimal unified diff that adds the required regime and fitness hooks. The approach follows additive drive rules and avoids any secret material or production endpoints.

<!-- drafted by the CIOS dev queue (job #16444, model tier mid); merged on green CI, reported -->
## Paper study of intraday seasonality on kraken BTC/USDT

This report examines intraday patterns in historical Kraken BTC/USDT data using only paper and testnet methods. CIOS kernel modules supply the required logic. Paper kraken backtest and paper kraken filter files compute session filters and correlation checks on supplied price arrays. Paper slope filter and paper regime modules detect slope changes and regime shifts without live execution. Walkforward and batch walkforward routines expand training windows on returns series to validate seasonality signals. All operations remain inside the kernel paper fitness and paper risk components. No mainnet access, wallets, or keys are involved at any stage. Test vectors confirm that removing the filter logic causes the session hourly checks to fail. The host gate passes and CI reports green after the documented changes. Evidence consists of the failing test output before the update and the applied unified diff that restores correct behavior. The study stays within the documented paper only constraints.
