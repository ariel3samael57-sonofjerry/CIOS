# botlib — shared financial-analysis math library

Shared by the Kraken crypto paper-trading arm and the OANDA forex
paper-trading arm. **Paper only — never live trading, never real money.**

Pure stdlib (`math`, `statistics`, `random`, `json`) — no third-party
dependencies, so both arms can import it without dependency risk.
(System python3 has numpy but no pandas; this library deliberately uses
neither.)

Location: `/root/cios/botlib/` — `__init__.py`, `indicators.py`,
`strategies.py`, `backtest.py`, `validate.py`, `advanced.py`,
`trials.py`, `self_analysis.py`, `tests/test_botlib.py` (stdlib
`unittest`; run `python3 tests/test_botlib.py`), plus `verify.py`
(verification script, not part of the import surface).

## Indicators (`indicators.py`)

Every indicator is a pure function taking plain Python lists of floats
(`closes`, `highs`, `lows`, `volumes`) and returning lists/floats of the
same length. `None` marks warm-up bars where the indicator is undefined.
No look-ahead: the value at index `i` uses only data up to `i`.

| Group | Indicators |
|---|---|
| Trend | `sma`, `ema` (seeded on first value — matches the forex arm's `strategy.ema` exactly), `wma`, `macd` (line/signal/histogram), `adx` (+DI/-DI, Wilder), `ichimoku` (tenkan/kijun/senkou A/B/chikou, plotted at displaced positions, no look-ahead), `parabolic_sar` |
| Momentum | `rsi` (Wilder), `stochastic` (%K/%D), `williams_r`, `roc`, `cci` |
| Volatility | `bollinger` (population std), `atr` (Wilder), `keltner`, `donchian`, `historical_volatility` (annualised log-return std) |
| Volume | `obv`, `vwap` (rolling or cumulative), `accumulation_distribution` |
| Support/resistance | `fibonacci_retracements` (23.6/38.2/50/61.8/78.6 + extensions 127.2/161.8 from a swing high/low), `pivot_points` (classic + R1–R3/S1–S3) |
| Statistical | `rolling_correlation`, `cointegration` (Engle-Granger: OLS hedge ratio + ADF-style test on residuals with a MacKinnon critical-value table + mean-reversion half-life), `zscore` (rolling), `volatility_regime` (ATR percentile → high/normal/low), `trend_vs_range` (ADX threshold), `hurst` (rescaled-range R/S on log returns: ~0.5 random walk, >0.5 persistent/trending, <0.5 mean-reverting) |

## Strategies (`strategies.py`)

Common interface: a strategy factory takes keyword parameters and returns
`generate_signals(ohlc) -> list[int]`, where `ohlc` is a dict with
`open/high/low/close/volume` lists and the result is the desired position
per bar (`+1` long, `-1` short, `0` flat), same length as `close`.

```python
from botlib import make_strategy
fn = make_strategy("ema_cross", fast=12, slow=26)
signals = fn({"open": [...], "high": [...], "low": [...],
              "close": [...], "volume": [...]})
```

`REGISTRY` maps name → factory; `make_strategy(name, **params)` builds one.
Every built strategy carries `.factory` and `.params` so the validation
gate can perturb its parameters and the trials record can name it.

| Strategy | Idea |
|---|---|
| `ema_cross(fast, slow)` | Long when fast EMA > slow EMA. Signals start at `slow+1`, matching the forex evaluator, so the H4 backtest reproduces exactly. |
| `macd_trend(fast, slow, signal)` | Long when MACD line > signal line. |
| `adx_trend(fast, slow, adx_period, adx_threshold)` | EMA direction, flat while ADX < threshold (range filter). |
| `rsi_mean_reversion(period, oversold, overbought)` | Long < oversold, short > overbought, hold between. |
| `bollinger_mean_reversion(period, num_std)` | Long below lower band, short above upper band. |
| `zscore_mean_reversion(period, entry_z, exit_z)` | Long z < −entry, short z > entry, flat \|z\| < exit. |
| `momentum(rsi_period, stoch_period, roc_period, ...)` | RSI + Stochastic + ROC composite vote (≥2 of 3). |
| `donchian_breakout(period)` | Breakout vs prior-period high/low (no look-ahead). |
| `bollinger_squeeze_breakout(...)` | Breakout out of a Bollinger squeeze (bandwidth in lowest N%). |
| `atr_breakout(period, atr_mult, ...)` | Breakout beyond prior high/low ± ATR multiple. `atr_stop_target(entry, atr, direction, stop_mult, target_mult)` gives the stop/target. |
| `pairs_zscore(lookback, entry_z, exit_z, hedge_ratio)` | Cointegration pair strategy; `ohlc` must also carry `close2` (leg B). Signals are the *spread* position. |

### Combining strategies (novel formulas)

```python
combine_signals([sig_a, sig_b], weights=[1.0, 0.5])  # weighted vote -> [1/-1/0]
composite_strategy("rsi+atr", [(fn_a, 1.0), (fn_b, 0.5)])
```

The evolve loop proposes novel composites with these primitives and tests
them through the false-positive gate.

### Candidate sampling — the keep-trying rule

```python
sample_candidates(families=None, rng=42, tried=[...], n=6)
# -> [{'family': 'ema_cross', 'params': {...}}, {'family': 'composite',
#     'components': [{'family': ..., 'params': ..., 'weight': ...}, ...]}, ...]
```

* Randomises parameters inside sane per-family ranges (not a handful of
  hand-picked sets).
* Excludes any `(family, params)` already in `tried` (build `tried` from
  the trials record — see `trials.py`).
* If one family accounts for >50% of the tried failures, it is sampled
  with lower probability (weight 0.25) and other families instead.
* ~25% of proposals are `composite` candidates from two different
  families.
* Seedable via `rng` (a `random.Random` or int seed) for reproducibility.

## Backtester (`backtest.py`)

```python
backtest(closes_or_ohlc, signals, cost=None, bars_per_year=None)
# cost FX:   {'spread_pips': 1.5, 'pip_size': 0.0001}
# cost crypto: {'fee_rate': 0.001, 'slippage': 0.0}
```

Semantics (identical to `forexbot-evolve.evaluate`): a position opens at
the close of the bar where the desired position first becomes non-zero;
on a flip the old position closes at that bar's close and the new one
opens at the same close; spread/fee is charged once per completed trade,
on close; any open position is closed at the final close. Returns
`trades` (entry/exit idx, direction, prices, gross/cost/net pnl in price
units and in pips when `pip_size` is given), `n_trades`, `win_rate`,
`profit_factor`, `total_pnl`, `total_pips`, `avg_win`, `avg_loss`,
`expectancy`, `sharpe` (per-trade Sharpe; annualised only when
`bars_per_year` is given), `max_drawdown` (positive magnitude, from the
equity curve), `equity_curve`.

## Validation gate (`validate.py`)

```python
validate_strategy(ohlc_by_asset, strategy_fn, cost,
                  n_candidates_tested=1, min_trades=30,
                  all_pvalues=None, costs_by_asset=None, **thresholds)
# -> {'pass': bool, 'reasons': [str, ...], 'details': {...}}
```

Checks (all must pass; every failure appends a human-readable reason and
`details` holds the numbers for the evolve logs):

1. **Minimum sample size** — total trades across assets < `min_trades`
   (default 30) → FAIL.
2. **Out-of-sample** — 70/30 time split per series. FAIL if OOS net ≤ 0,
   OOS profit factor < 1.0, or OOS efficiency (OOS net / IS net) < 0.3.
3. **Walk-forward** — 4 folds (train window k, test next window). FAIL if
   efficiency (mean test net / mean train net) < 0.4 or fewer than half
   the folds are profitable.
4. **Multiple-testing correction** — p-value from a one-sample t-test of
   mean trade return vs 0 (normal approximation). Bonferroni
   (`p * n_candidates_tested`) must be < 0.05 (alpha); Benjamini-Hochberg
   is also computed when `all_pvalues` is supplied and reported in
   `details`.
5. **Robustness** — (a) split-half: neither half may lose more than 50%
   of the full-run net; (b) volatility regimes (median-ATR split): no
   regime may lose more than 1.0× |full net|; (c) parameter perturbation:
   every numeric parameter re-run at ±10% must stay positive and within
   50% of base net; (d) doubled costs: net must stay > 0.

### The gate is a filter, NOT a stopping condition (Adam's rule)

If a cycle produces zero promotions, the evolve loop must **NOT** stall,
stop, or sit idle with the same candidates. It must generate **new**
candidates each cycle — fresh parameter sets, new indicator combinations,
new novel formulas, different strategy families — and vary the search
when stuck (if one family keeps failing validation, try a different
family). `sample_candidates` + the trials record are the machinery for
that. A gate failure is information (what failed and why), never a
reason to stop.

## Trials record (`trials.py`)

```python
record_trial(path, candidate_spec, validation_result)  # appends one JSONL record
load_trials(path)  # -> [ {at, family, params, pass, reasons, metrics}, ... ]
# [] when the file does not exist.
```

The evolve loop calls `record_trial` for **every** candidate tested, so
there is a persistent record of what was tried and why each failed, and
the sampler's `tried` argument is built from these records.

## Advanced math (`advanced.py`)

| Function | What it does |
|---|---|
| `garch_fit(returns)` | GARCH(1,1) by grid search (α, β) + method-of-moments ω; returns `{'omega','alpha','beta','loglik','sigma2'}`. |
| `garch_forecast(fit, last_return, horizon=1)` | Multi-step variance forecast (converges to unconditional variance). |
| `ewma_volatility(returns, lam=0.94)` | RiskMetrics-style EWMA conditional variance series. |
| `forecast_volatility(closes, method='garch'\|'ewma')` | Next-period volatility forecast (per-period std). |
| `detect_regimes(ohlc, ...)` | Per-bar `'trend'` / `'range'` / `'high-vol'` from ADX + ATR percentile. |
| `regime_persistence(regimes)` | Transition counts/probabilities + per-state persistence. |
| `kelly_fraction(win_prob, win_loss_ratio, fraction=1.0, cap=0.25)` | Kelly `f* = p − (1−p)/b`, fractional-Kelly option, floored at 0, capped. |
| `risk_of_ruin(win_prob, win_loss_ratio, risk_fraction, bankroll_units=None)` | Gambler's-ruin approximation `((1−edge)/(1+edge))^N`, `edge = p·b − q`, `N = 1/risk_fraction` by default; 1.0 with no edge. |
| `ou_half_life(series)` / `ou_half_life_detail(series)` | OU mean-reversion half-life from the regression of Δx on lagged x (`−ln2/λ`); `None` when λ ≥ 0. |

Correlation/cointegration live in `indicators.py`
(`rolling_correlation`, `cointegration`) and feed the pairs strategy;
`cointegration` also reports the spread's half-life.

## Self-analysis (`self_analysis.py`)

The analysis half of the evolution loop — a standalone analyser the
evolve loops call each cycle. Input: a list of trade dicts with flexible
field names (`asset`/`pair`/`symbol`, `strategy`, `direction` or
`side`, `pnl`/`net` and/or `pnl_pips`, entry/exit price/idx/ts,
`regime`). Missing optional fields skip that breakdown, never crash.

* `analyze_trades(trades, ohlc_by_asset=None, regimes_by_asset=None)` →
  report with `overall`, `by_strategy`, `by_pair`, `by_regime` (label on
  the trade, else derived from `regimes_by_asset` at the entry index),
  `by_hour`, `loss_patterns` (top-5 losing trades + worst drawdown
  episode), `drawdown` (max drawdown, longest drawdown in trades,
  worst-drawdown index range).
* `compare_live_vs_backtest(live_metrics, backtest_metrics, ...)` →
  flags per strategy: live net/trade < 50% of backtest, live win rate
  > 10pp below backtest, or live profit factor < 1.0 while backtest was
  > 1.2. Each flag is `{strategy, metric, live, backtest, severity}`.
  This is the false positive the gate missed — self-analysis must
  catch it.
* `detect_failure_patterns(report)` → `[{description, evidence}]`;
  only patterns with ≥ 5 trades of evidence (losing regimes, pairs
  concentrating losses, losing hours, net-negative strategies).
* `improvement_directives(report, live_vs_backtest_flags=None)` →
  `{drop, focus, fix}`. **Live outranks backtest:** any strategy with
  live net < 0 over 20+ trades is dropped, even if it passed the gate.
  `focus` lists the best live-expectancy families/regimes; `fix` pairs
  each failure pattern with a concrete suggestion. With < 20 live trades
  total it returns empty directives + a note and drops nothing.

### How the evolve loop should call it each cycle

```
analyse -> directives -> focus/drop -> evolve -> analyse again
```

1. `analyze_trades(live_trades)` → report.
2. `compare_live_vs_backtest(report['by_strategy'], promoted_metrics)` →
   divergence flags.
3. `improvement_directives(report, flags)` → drop losers, focus the
   search on what works live, fix what fails.
4. `sample_candidates(tried=load_trials(...))` → fresh candidates,
   biased toward the `focus` families/regimes and away from the dropped
   ones and the dominant failed families.
5. `validate_strategy(...)` each candidate → `record_trial(...)` for
   every one. Promote only what passes the gate.
6. If nothing passes: **keep trying** — step 4 again with new
   candidates. The gate filters; it never stops the search.

## How each evolve loop should call the library

**Forex evolve** (`forexbot-evolve.py`): replace/augment the EMA-only
candidate list with `sample_candidates(tried=load_trials(record_path))`,
build each spec with `make_strategy` / `composite_strategy`, backtest
with `backtest(..., cost={'spread_pips': 1.5, 'pip_size': pip})`,
validate with `validate_strategy` (per-pair `pip_size` via
`costs_by_asset`), `record_trial` every candidate, and promote only on
`pass` — keeping the existing promotion rule (>25% better net pips and
profit factor > 1.2) as an additional bar on top of the gate. Run
`analyze_trades` on the paper-loop's live trades each cycle and apply
`improvement_directives` (drop live losers).

**Kraken evolve**: same pattern with crypto costs
(`{'fee_rate': ..., 'slippage': ...}`) and the Kraken paper-stats
format; `pairs_zscore` / `cointegration` cover pair trades between
correlated coins.

## Standing rules

* **Free APIs needing a signup are never auto-registered; they go on the
  list for Adam to approve.** Whenever the system (the evolve loops, the
  self-dev loops, future surveys, any agent) finds a free API that
  requires a signup/account, it must NOT sign up automatically — it
  surfaces the API to Adam as a prompt or a list so he can decide and
  approve it himself. The "APIs and access" table in the run log is that
  list, and the datasources catalog marks free-account APIs with
  `needs_adam_approval: True`. No accounts are created, no keys are
  requested, without Adam's explicit approval — one by one.

## Verification status (2026-11-28)

* `python3 -m py_compile`: clean on every file.
* `python3 tests/test_botlib.py`: 62 tests, all passing (hand-computed
  indicator values incl. RSI 70.46 on the Investopedia example,
  cointegration on synthetic pairs, Hurst, Kelly 0.2, risk-of-ruin,
  GARCH recursion, EWMA, OU half-life, sampler exclusion/bias,
  trials round-trip, self-analysis breakdowns).
* H4 EMA reproduction: **BLOCKED by missing data** — the candle cache
  (`/root/cios/forexbot/state/candles-cache.json`) is empty (`{}`) and
  OANDA is still in maintenance (HTTP 520 on all candle requests as of
  2026-11-28 14:10 ET), so the real 400 H4 candles are unavailable and
  the 94-trade / 1120.7-net-pips reference cannot be re-run directly.
  What was verified instead: the backtester agrees **exactly** with the
  real forex evaluator (`forexbot-evolve.evaluate`, imported and run) on
  shared synthetic closes — same trades, same net pips, same profit
  factor — so when OANDA recovers, re-running on the real cache should
  reproduce the reference. Re-run `verify.py` once the cache is
  repopulated.
* Overfit rejection: verified — a cherry-picked strategy fails the gate
  with 7 reasons (too few trades, OOS net ≤ 0, OOS PF < 1.0, OOS and
  walk-forward efficiency, 0/4 folds profitable, Bonferroni p = 1).
* H4 EMA validation on genuine data: **not yet possible** (same data
  gap). On synthetic 7-major random-walk data the gate honestly returns
  FAIL (Bonferroni-adjusted p 0.22 ≥ 0.05 — no edge in random data, as
  expected). The genuine verdict must be re-run when real candles exist.

## Not yet built (flagged for the parent, not in this task's spec)

* **News-sentiment module** (Adam 09:19 ET) and **cross-market capital
  flow module** incl. multi-currency/global scope and DEX liquidity
  pools (Adam 09:23–09:26 ET) were noted in memory during this build but
  were not part of the assigned task spec for this library; they need
  their own build task (data sources are free public APIs only; gaps
  documented, not faked).

## Mining-cost valuation (`valuation.py`)

Production cost as a long-term fair-value reference for mineable
(proof-of-work) coins, for the buy-and-hold / position strategy class.
Paper only — never live trading, never real money. Pure stdlib.

**Formula:** `cost_per_coin = (hashrate x efficiency_J_per_hash x 86400
/ 3.6e6 x elec_price_$/kWh) / ((86400 / block_time_s) x block_reward)`.
Units: hashrate [hash/s] x efficiency [J/hash] = power [W]; x 86400 s/day
/ 3.6e6 J/kWh = energy [kWh/day]; x $/kWh = $/day; divided by coins mined
per day. Electricity price is the roughest input, so `fair_value()` always
reports the cost under $0.03 / $0.05 / $0.08 / $0.10 per kWh — never a
single number as exact.

**Coins covered:** BTC, LTC, BCH, DOGE, ZEC, XMR (all in the Kraken bot
universe) plus ETC (profile only — not in the universe, and its hashrate
has no free no-key API, so a stale documented figure is used, labelled
as such). Halving schedules are in each coin's profile: BTC/BCH halve
every 210,000 blocks (next ~Apr 2028), LTC every 840,000 blocks (next
~Jul 2027), ZEC every 5,040,000 blocks post-NU7 (next ~Nov 2028);
DOGE pays a fixed 10,000/block forever and XMR a flat 0.6/block tail
emission — neither halves. ETC cuts 20% every 5,000,000 blocks (ECIP-1017).

**Where it does NOT apply:** proof-of-stake and non-mineable coins. ETH
has been PoS since the Merge — `fair_value("ETH")` returns
`applicable: False` rather than a number; same for SOL, XRP, ADA, etc.

**Signal convention** (same `generate_signals(ohlc)` pattern as
`strategies.py`): `valuation_signal(price, cost)` returns `+1` long-bias
when price is at or below production cost, `0` neutral, `-1` caution
when price is >= 2.5x cost. `valuation_strategy(symbol, ...)` is a factory
returning `generate_signals(ohlc, cost_series=None)`; `register_valuation_strategies(registry)`
adds `valuation` plus per-symbol factories (`valuation_btc`, ...) to a
strategy registry so the evolve loops can test it through the
false-positive gate like any other family. LTC/DOGE are merged-mined:
`merged_mining_value()` allocates their shared Scrypt energy cost by
revenue share — the standalone figures overstate both and are upper bounds.

**Live run 2026-11-28** (run log `~/workspace/mining-cost-valuation-2026-11-28.md`):
at the $0.05/kWh reference, BTC $47,236 cost vs $59,291 price (P/C 1.26,
neutral); BCH $180 vs $205 (1.14, neutral); ZEC $90 vs $724 (8.01,
caution); XMR $120 vs $429 (3.58, caution); LTC+DOGE merged P/C 1.58
(neutral — the standalone LTC P/C 0.26 is misleading); ETC $12.70 vs
$5.76 (0.45, long-bias, on a stale hashrate). The model is a long-term
fair-value reference, not a timing signal; hashrate follows price as well
as leading it, hardware efficiency improves over time, and fees are excluded.

**Free data sources (no key, no account):** BTC hashrate mempool.space;
LTC litecoinspace.org; BCH/DOGE/ZEC/XMR Blockchair public `/stats`;
prices Kraken public Ticker, fallback CoinGecko free API. All fetchers
fail gracefully (`{"ok": False, ...}`, never raise).

## Relationships (`relationships.py`)

Systematic, re-runnable relationship study across every asset class
the bots watch. **Paper only -- pure analysis, no orders, no keys.**

* **Persistence first.** `append_snapshot(path, snapshot)` /
  `load_history(path)` keep a JSONL history (one snapshot per row:
  `{ts, prices: {asset: price}}`); the study only ever correlates
  accumulated history, never a single snapshot. Live history:
  `/root/cios/botlib/out/relationship_history.jsonl`. A pair with too
  few overlapping observations is reported `insufficient data`
  (min 30 return obs for correlations/lead-lag/beta, 100 closes for
  cointegration, 5 shock events for contagion) -- never a correlation
  from a handful of points. All correlations are on **log returns**,
  never raw prices.
* **Analysis.** `rolling_correlation` (reuses
  `indicators.rolling_correlation`), `correlation_by_regime` (regimes
  from `advanced.detect_regimes`: trend / range / high-vol, plus
  `market_regimes` risk-on/off), `lead_lag(a, b, max_lag)` (signed
  lags, names the leader), `cointegrated_pairs` (Engle-Granger via
  `indicators.cointegration`, hedge ratio + half-life),
  `beta` / `betas_vs_market` (OLS slope), `shock_propagation`
  (mean move in each other market after a sharp move in one, and the
  speed in bars to half the eventual move).
* **Signals (standard `generate_signals(ohlc)` interface, +1/-1/0,
  no look-ahead).** `lead_lag_signal`, `spread_signal`,
  `correlation_breakdown_signal`, as factories `rel_lead_lag`
  (needs `ohlc["close_leader"]`), `rel_spread` and
  `rel_corr_breakdown` (need `ohlc["close2"]`). Register with
  `register_relationship_strategies(registry)` -- e.g. into
  `strategies.REGISTRY` -- and the evolve loops can propose them and
  `validate.validate_strategy` gates them like any other strategy.
  Wiring them into the evolve loops is the wiring agent's job; this
  module only exposes the hook.
* **Re-runnable study.** `run_relationship_study(series_by_asset,
  market="BTC", ...)` -> report `{at, correlations, lead_lag,
  cointegrated, betas, contagion, breakdowns, regime_correlations}`;
  `compare_studies(prev, new)` -> `{strengthened, weakened, broken,
  flipped, new_cointegrated, lost_cointegrated}`.
* **Runner.** `python3 run_relationship_study.py` (every 6h, same
  cadence as the evolve loops): persists a fresh free snapshot, runs
  the study on Kraken 5m OHLC (50 pairs, Nov 26-28 window after
  timestamp alignment) and on daily closes (Kraken daily OHLC for the
  majors + Yahoo S&P 500 / gold / EUR-USD), compares with the previous
  report, writes `/root/cios/out/relationship-study-{5m,daily}-<date>.json`
  (+ `-latest.json`). First run 2026-11-28: crypto moves as one block
  (BTC/ETH 5m r=0.924, daily r=0.940; no lead-lag leader at any lag --
  everything is contemporaneous), BTC/SP500 daily r=0.646, BTC/gold
  0.447, BTC/EURUSD 0.086; only clean cointegrated pair is the two
  gold tokens PAXG/XAUT (hedge ratio 1.009, half-life 1.5 bars).
  Forex candles: none -- OANDA cache still empty / in maintenance, so
  EUR/USD comes from the free Yahoo proxy. Tests:
  `python3 tests/test_relationships.py` (19 tests, stdlib unittest).
