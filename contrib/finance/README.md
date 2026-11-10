# cios_finance: the CIOS financial arm

Proposed repo path: `contrib/finance/`. It is a host-side Python package, like the other `contrib/` projects. The kernel build does not include it.

This package merges the trading bots from both of Ariel's Drives into one layout:

| Source | Where it came from | What it supplies |
|---|---|---|
| Kraken Alpha 9–68, `13.0-reconstructed` | Drive 1 `bots/kraken_alpha_968_reconstructed (1).zip` (the newest of the two zips) | The decision spine: alpha base and registry, six alpha families, ensemble scorer, risk governor, **ExecutionAuthority** (the only place an order intent is created), live adapter and compat helpers |
| GlobalQuantSystem V1–V4 | Drive 2 `Software_Projects/GlobalQuantSystem*` | V4 is the base: Hurst + Fourier brain, market-maker quotes, FinBERT shield, accountant. V1–V3 add the items below |
| Project NeoCortex V3 | Drive 2 `Software_Projects/Project_NeoCortex_V3` | Whale order-book imbalance, Darwin RL network, 5 % drawdown kill switch, asset universe |
| Drive 1 loose bots | Drive 1 `bots/*.py` | Kraken REST signing (`kraken_price_predictor`), fractal-momentum predictor, fee-aware ML target and USD/USDT pair discovery (`kraken_ai_bot`), MA-cross + RSI forex strategy and MT5 data (`forex_com_ai_trade_bot`) |

What GQS V1–V3 add beyond V4:
- **V1:** the top-500 universe scan (`connectors/universe.py`), the GradientBoosting direction model (`brain/ml.py`, `kind="gb"`), the Prometheus confidence gauge (`metrics.py`), and the FIFO tax rows (`accounting/ledger.py`).
- **V2:** async ccxt (`CcxtExchange(async_mode=True)`), the RandomForest model with the win-rate/RR output, tenth-Kelly sizing, the correlation guard (a stub in V2, implemented here), and the −15 % tax-loss harvest check (`risk/sizing.py`).
- **V3:** the cross-exchange gap finder (`strategies/arbitrage.py`), the Fourier cycle, the sentiment blacklist at −0.4 (`shield/sentiment.py`), and the plain-csv ledger.

The original sources are kept verbatim in `legacy/`, with only the Drive doc-export headings removed. They are for reference only and are not imported.

## Layout

```
cios_finance/
  config.py            defaults (paper), YAML/JSON loader, live gate
  journal.py           CIOS journal binding (contrib/seal/cios_journal.py)
  features/            RSI/EMA/MACD/ATR/Bollinger, Hurst, FFT cycle, fractal dim, whale imbalance
  brain/               HurstFourierBrain (GQS V4), DirectionClassifier (GQS V1-V3 + kraken_ai_bot), MarketCortex (NeoCortex)
  strategies/          Kraken alpha base/registry/families + merged alphas, arbitrage, market maker
  ensemble/ opportunity/  Kraken ensemble scorer and Opportunity
  risk/                RiskGovernor (+cooldown, kill switch, Kelly cap), sizing helpers
  shield/              SentimentShield (keyword offline default, FinBERT optional)
  execution/           ExecutionAuthority (single chokepoint), PaperBroker
  accounting/          FIFO TaxLedger (csv)
  connectors/          synthetic (offline), ccxt (Binance/Kraken), Kraken REST, MT5, universe
  integration/         AlphaLiveAdapter, compat shapes
  metrics.py           optional Prometheus gauge
  __main__.py          financectl: status | preflight | paper | arb
config/  finance.example.yaml, universe.json
tests/   test_smoke.py (imports every module with sockets disabled), test_paper_cycle.py
legacy/  verbatim originals
```

## Paper by default

Live order routing needs **all** of the following:
1. The config says `mode: live` and `live_trading: true`.
2. The environment sets `FINANCE_LIVE_TRADING=true`.
3. A live order manager is passed to `AlphaLiveAdapter(..., live_order_manager=..., dry_run=False)` in code.

If any of these is missing, intents go to `PaperBroker`, which makes simulated fills and uses no network. All alphas ported so far are marked `reconstructed` / `is_experimental`. The ensemble therefore keeps them in **shadow**, and they cannot create intents until someone promotes one after backtesting. `tests/test_paper_cycle.py` shows what promotion looks like. No module in this package wraps an exchange order call. The ccxt, Kraken REST and MT5 connectors are read-only. A live order manager is the follow-up, and it should implement `LiveOrderManager.submit_intent`.

```
pip install -r requirements.txt          # core only
python -m cios_finance preflight
python -m cios_finance paper --journal data/finance.journal
python -m pytest -q
pip install -r requirements-extras.txt   # ccxt, requests, sklearn, torch, transformers, prometheus
```

## Logging: the CIOS journal contract

All runtime events go through `cios_finance.journal.FinanceJournal`. It calls `format_line` from `contrib/seal/cios_journal.py`, which it loads by path the same way `contrib/reptilian/cios_journal.py` does. Each line is exactly the kernel journal text:

```
INF fin paper buy XBT/USD 0.020
WRN fin shield blacklist ETH/USD score=-1.00
ERR fin shield emergency stop
DBG fin risk deny XBT/USD cooldown_active
```

- `TAG` is `INF`, `WRN`, `ERR` or `DBG`, followed by one space, and the message is clipped to 79 characters.
- Lines carry no timestamps, pids or JSON (see `docs/contracts/telemetry-log.md`).
- Messages start with `fin` so they stay distinct from other subsystems inside the 64-entry ring.
- Outside the CIOS tree, a byte-identical fallback is used. `python -m cios_finance status` shows which implementation is active (`journal_impl`).
- Rich diagnostics, such as the adapter's dict results, stay in Python return values. They are not journaled.

## Secrets

- `.env.example` lists variable names only. Keys are read from the environment.
- The connectors accept the legacy names (`B_KEY`, `K_SECRET`, `BINANCE_SECRET_KEY`, …) as aliases.
- No credential values from either Drive are in this tree. The Drive `.env` files contained placeholders only.

## Bugs fixed while porting

These are documented in each module's docstring:
- V3 imported `scikit_learn`.
- V3 used `np` and `datetime` without importing them.
- NeoCortex's accounting was missing `import os`.
- NeoCortex taxed the full notional of every trade.
- V4 taxed losses.
- V1 `main.py` logged a fabricated +1 % trade.
- V4 imported `modules.arbitrage_v4`, which was never shipped. Its replacement is `strategies/arbitrage.py`.
- NeoCortex imported `modules.connectors.ExchangeBridge`, which was never shipped. Its replacement is `connectors/ccxt_exchange.py`.
- The FFT argmax always picked the DC term.
- The V4 market-maker quotes sat outside the spread, although the comment said inside.
- The Darwin network was missing a ReLU, and its RL loss ignored the action taken.
- The ML label leaked the future bar.
- The Kraken adapter created every intent twice and synced risk state after evaluation.
- The Kraken governor never enforced `cooldown_seconds`.
