# Kraken Alpha 9–68 Architecture (Reconstructed)

**Status**: Fully reconstructed architecture based on descriptions from prior build threads.  
**Important**: Exact original Alpha 9–68 formulas were not recoverable. All signal logic is marked `reconstructed`. Experimental / reconstructed alphas run in **shadow-only** mode by default and cannot affect live orders.

## Design Principles

- Single Execution Authority — no Alpha module can place orders.
- Multi-timeframe (1m / 5m / 10m / 15m).
- Alpha families: trend, momentum, breakout, mean-reversion, volume, relative strength.
- Volatility & regime detection.
- Order-book / liquidity / spread / slippage / fee-aware expected value.
- Opportunity Engine + candidate ranking.
- Ensemble scoring with strict shadow isolation for experimental alphas.
- Dynamic position sizing, stops, trailing exits, cooldowns.
- Drawdown & daily-loss governors.
- Persistent nonce, idempotent intents, partial-fill handling, reconciliation.
- Crash recovery & full state journaling.
- Explicit live gate.

## Quick Start

```bash
cd kraken_alpha_968_reconstructed
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp config/config.example.yaml config/config.yaml
# Edit config.yaml and set API keys via environment or .env

./botctl preflight
./botctl status
./botctl scan XBT/USD ETH/USD
./botctl opportunities
```

Live trading is disabled until you explicitly set `LIVE_TRADING=true` **and** pass the preflight gate.

## Architecture Overview

```
Market Data (multi-TF OHLC + order book)
        ↓
Feature / Regime Layer
        ↓
Alpha Registry (Alpha 09 … 68)
        ↓
Opportunity Engine
        ↓
Ensemble / Orchestration (shadow isolation)
        ↓
Risk & Sizing Governor
        ↓
Execution Authority  ←── only this layer can create order intents
        ↓
Kraken Adapter + Nonce + Reconciliation + Journal
```

## Key Modules

| Path | Responsibility |
|------|----------------|
| `kraken_alpha/alphas/base.py` | AlphaBase interface + AlphaSignal |
| `kraken_alpha/alphas/registry.py` | Discovery & loading of all alphas |
| `kraken_alpha/opportunity/` | Candidate generation & ranking |
| `kraken_alpha/ensemble/` | Weighted scoring + shadow mode |
| `kraken_alpha/risk/` | Governor, sizing, exits |
| `kraken_alpha/execution/authority.py` | Single chokepoint for order intents |
| `kraken_alpha/storage/` | Journal, events, intents, positions |
| `botctl` | CLI |

## Shadow Mode

Any alpha with `is_experimental=True` or `reconstructed=True` can only write diagnostics. It is excluded from the live ensemble score that reaches the Execution Authority.

## License & Disclaimer

This is a reconstructed research / engineering artifact. It is not financial advice. Use at your own risk. Live trading requires explicit opt-in and passing all safety gates.
