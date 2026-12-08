import sys

def replay(events):
    bids = {}
    asks = {}
    for ev in events:
        if not isinstance(ev, tuple) or len(ev) != 4:
            raise ValueError("unknown event kind")
        kind = ev[0]
        if kind not in ("add", "cancel", "trade"):
            raise ValueError("unknown event kind")
        if kind == "trade":
            continue
        side = ev[1]
        if side not in ("bid", "ask"):
            raise ValueError("bad side")
        price = ev[2]
        qty = ev[3]
        if qty <= 0:
            raise ValueError("qty<=0")
        book = bids if side == "bid" else asks
        if kind == "add":
            book[price] = book.get(price, 0) + qty
        elif kind == "cancel":
            if price not in book or book[price] < qty:
                raise ValueError("cancel exceeding available qty")
            book[price] -= qty
            if book[price] == 0:
                del book[price]
    best_bid = max(bids) if bids else None
    best_ask = min(asks) if asks else None
    spread = (best_ask - best_bid) if best_bid is not None and best_ask is not None else None
    mid = ((best_bid + best_ask) / 2) if best_bid is not None and best_ask is not None else None
    bid_qty = sum(bids.values())
    ask_qty = sum(asks.values())
    return {"best_bid": best_bid, "best_ask": best_ask, "spread": spread, "mid": mid, "bid_qty": bid_qty, "ask_qty": ask_qty}

def vwap_trades(events):
    total = 0.0
    vol = 0.0
    for ev in events:
        if ev[0] == "trade":
            total += ev[2] * ev[3]
            vol += ev[3]
    return (total / vol) if vol > 0 else None

if __name__ == "__main__":
    v1 = replay([("add","bid",100,5),("add","bid",99,3),("add","ask",101,4),("add","ask",102,2)])
    assert v1["best_bid"] == 100
    assert v1["best_ask"] == 101
    assert v1["spread"] == 1
    assert v1["mid"] == 100.5
    assert v1["bid_qty"] == 8
    assert v1["ask_qty"] == 6
    v2 = replay([("add","bid",100,5),("add","bid",99,3),("add","ask",101,4),("add","ask",102,2),("cancel","bid",100,5)])
    assert v2["best_bid"] == 99
    v3 = replay([])
    assert v3["best_bid"] is None
    assert v3["spread"] is None
    assert v3["bid_qty"] == 0
    assert vwap_trades([("trade",100,2),("trade",110,2)]) == 105.0
    assert vwap_trades([]) is None
    try:
        replay([("add","bid",100,0)])
    except ValueError:
        pass
    else:
        assert False
    print("PASS")
