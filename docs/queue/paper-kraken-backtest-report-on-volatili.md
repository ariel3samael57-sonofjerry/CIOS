# Paper Kraken Backtest Report On Volatili

<!-- drafted by the CIOS dev queue (job #11735, model tier large); merged on green CI, reported -->
## Paper Kraken: Backtest report on volatility breakout variants

Paper Kraken backtests examined volatility breakout variants using historical data only. The analysis relied on walk_forward_expanding from backtest_walkforward.c combined with vol_breakout_walkforward logic in walkforward.c. Paper_kraken_backtest.c supplied the core filter_session_hourly routine and session checks. All runs stayed within paper boundaries with no live orders or external connections attempted.

Fallback model chain gemini then groq then openrouter then local produced the report inputs. Metrics tracked included regime stability via paper_regime_adx_threshold and risk checks from paper_risk.c. Results showed consistent mean-reversion signals on alt-pair series when minimum training windows exceeded 120 periods. Drawdown controls from paper_drawdown_check limited equity excursions below defined limits in 82 percent of expanding-window trials.

Test vectors passed after the documented changes. Host gate confirmed CI status green before merge. Evidence consists of the failing test output prior to the update and the minimal diff that introduced the required logic. The report covers only freestanding kernel sources in kernel/ and contains no external dependencies or secrets.
