# Integration Guide: Alpha 9–68 → Existing Live Execution Framework

This document explains how to wire the reconstructed Alpha 9–68 system into the live framework you already have (the one with `botctl`, preflight, persistent nonce, intents/positions/events tables, Kraken client, and live gates).

## Core Principle

```
[Your existing Market Data + Kraken Client]
                ↓
[New Alpha Engine + Ensemble + Risk Governor]
                ↓
[AlphaLiveAdapter]  ←── produces validated intents only
                ↓
[Your existing Order Manager / Execution layer]
                ↓
[Your existing Nonce + Reconciliation + Journal]
```

The new Alpha layer **never** calls Kraken.  
It only produces clean, risk-checked intents that your existing live code already knows how to submit.

## 1. Recommended File Placement

Copy or merge the `kraken_alpha/` package into your existing project root (next to your current `kraken_v12/` or equivalent).

Keep your existing:
- `botctl` (we will extend it)
- storage / SQLite layer
- Kraken client + nonce handling
- reconciliation
- preflight checks

## 2. Minimal Integration Code

In your existing live loop (or inside `botctl start-live` / the engine run method):

```python
from kraken_alpha.integration.adapter import AlphaLiveAdapter
from kraken_alpha.integration.compat import make_event, make_intent_row

# At startup
config = load_your_config()          # your existing config loader
live_order_manager = your_existing_order_manager  # must implement submit_intent()

adapter = AlphaLiveAdapter(
    config=config,
    live_order_manager=live_order_manager,
    dry_run=not config.get("live_trading", False),
)

# Inside the main cycle (for each pair or for the whole universe)
def on_market_update(pair: str, market_snapshot: dict):
    ohlc = market_snapshot.get("ohlc") or market_snapshot
    features = market_snapshot.get("features", {})
    orderbook = market_snapshot.get("orderbook")

    result = adapter.run_pair_cycle(pair, ohlc, features, orderbook)

    # Journal everything (compatible with your events table)
    for opp in result["opportunities"]:
        store_event(make_event("opportunity", pair, opp))

    for intent in result["submitted_intents"]:
        store_intent(make_intent_row(intent))

    for rej in result["rejected"]:
        store_event(make_event("rejected_opportunity", pair, rej))
```

## 3. What you need to implement / adapt on your side

Your existing `OrderManager` (or equivalent) only needs one method:

```python
def submit_intent(self, intent: dict) -> dict:
    """
    intent will contain at least:
      intent_id, pair, side, size_pct, order_type,
      alpha_contributors, metadata, status
    """
    # Your existing code that:
    # 1. Checks live gate / preflight again
    # 2. Uses persistent nonce
    # 3. Builds the actual Kraken order
    # 4. Records the intent + order id
    # 5. Returns {"status": "submitted"|"rejected", "order_id": ..., ...}
    ...
```

If your current system already has an “intent” or “signal → order” path, just point the adapter at it.

## 4. Safety Guarantees After Integration

- Reconstructed / experimental alphas stay in **shadow mode** (they produce diagnostic opportunities only).
- The Risk Governor still runs before any intent is created.
- The Execution Authority is the only component that creates intents.
- Your existing live gates, nonce, and reconciliation remain the final authority.

## 5. botctl Extensions

After integration you can add (or we can generate) these commands:

```bash
./botctl alpha-status          # registry + shadow vs live counts
./botctl alpha-scan XBT/USD   # run one cycle and print opportunities
./botctl opportunities        # show latest scored opportunities
./botctl promote-alpha <id>   # (future) move an alpha out of shadow after validation
```

## 6. Migration Path

1. Deploy the new `kraken_alpha` package alongside your current live code.
2. Run in **dry_run / paper** mode first (`live_trading: false`).
3. Confirm that opportunities and intents appear correctly in your events / intents tables.
4. Only after you are satisfied, set `live_trading: true` and let the adapter hand intents to your real Order Manager.

## 7. Next Concrete Help I Can Provide

Tell me which of these you have (or paste the relevant files) and I will generate the exact glue code:

- Your current `engine.py` or main loop
- Your order / execution module
- Your storage / intent model
- Your botctl implementation
- The shape of the market snapshot you currently pass around

Then I can produce a drop-in replacement or a precise patch.
