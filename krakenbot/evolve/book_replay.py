import collections

def replay(events):
    book = collections.defaultdict(int)
    best_bid = best_ask = spread = mid = bid_qty = ask_qty = None
    for event in events:
        if event[0] == "add":
            side, price, qty = event[1:]
            if side == "bid":
                book[price] += qty
                best_bid = max(book.keys() or [None])
                bid_qty = sum(book.values())
            elif side == "ask":
                book[price] += qty
                best_ask = min(book.keys() or [None])
                ask_qty = sum(book.values())
        elif event[0] == "cancel":
            side, price, qty = event[1:]
            if side == "bid" and price in book:
                book[price] -= qty
                if book[price] <= 0:
                    del book[price]
                best_bid = max(book.keys() or [None])
                bid_qty = sum(book.values())
            elif side == "ask" and price in book:
                book[price] -= qty
                if book[price] <= 0:
                    del book[price]
                best_ask = min(book.keys() or [None])
                ask_qty = sum(book.values())
        elif event[0] == "trade":
            pass
        else:
            raise ValueError("unknown event kind")
    spread = best_ask - best_bid if best_bid is not None and best_ask is not None else None
    mid = (best_bid + best_ask) / 2 if best_bid is not None and best_ask is not None else None
    return {"best_bid": best_bid, "best_ask": best_ask, "spread": spread, "mid": mid, "bid_qty": bid_qty, "ask_qty": ask_qty}

def vwap_trades(events):
    total_price = total_qty = 0
    for event in events:
        if event[0] == "trade":
            price, qty = event[1:]
            total_price += price * qty
            total_qty += qty
    return total_price / total_qty if total_qty != 0 else None

if __name__ == "__main__":
    assert replay([("add","bid",100,5),("add","bid",99,3),("add","ask",101,4),("add","ask",102,2)]) == {'best_bid': 100, 'best_ask': 101, 'spread': 1, 'mid': 100.5, 'bid_qty': 8, 'ask_qty': 6}
    assert replay([("cancel","bid",100,5)]) == {'best_bid': 99, 'best_ask': 101, 'spread': 2, 'mid': 99.5, 'bid_qty': 3, 'ask_qty': 6}
    assert replay([]) == {'best_bid': None, 'best_ask': None, 'spread': None, 'mid': None, 'bid_qty': 0, 'ask_qty': 0}
    assert vwap_trades([("trade",100,2),("trade",110,2)]) == 105.0
    assert vwap_trades([]) is None
    print("PASS")
