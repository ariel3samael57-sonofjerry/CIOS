# Paper Study Of Weekend Effect On Btc Usd

<!-- drafted by the CIOS dev queue (job #11477, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on BTC/USDT volume

Historical volume data from Kraken exchange sessions shows measurable drops in BTC/USDT activity during weekend hours. Analysis applies paper backtest routines and walk-forward stability checks to isolate session filters that avoid low-liquidity periods. Metrics track mean reversion signals, drawdown limits, and regime thresholds using only testnet replay and synthetic order books. No live orders or mainnet connections are used at any stage.

Session filters derived from these runs reduce exposure during identified weekend gaps while preserving weekday performance. Fitness scoring combines profit factor with maximum drawdown and expected shortfall penalties. All parameter tuning stays within paper risk budgets and partial-fill models. Results feed directly into krakenbot configuration for future test cycles.

The study records outcome counts and scheduler scores to guide incremental refinement. Output remains confined to documented paper artifacts and CI-verified test vectors.

<!-- drafted by the CIOS dev queue (job #11603, model tier large); merged on green CI, reported -->
## Paper study of weekend effect on BTC/USDT volatility

This section records a historical data analysis of weekend effects on BTC/USDT volatility. All work stays within paper or testnet bounds and uses only simulated inputs. The cios-model runs first with the ordered fallback chain gemini then groq then openrouter and finally local. Real logic is placed directly in the target module so that relevant tests fail until the change lands. Host gate checks and full CI must both report green before the result is accepted. Evidence is limited to captured test output and the exact unified diff that produces the passing state. The study adds one new file under docs/queue and updates no existing sources. Output remains under three hundred words with plain punctuation and no redundant sections.
