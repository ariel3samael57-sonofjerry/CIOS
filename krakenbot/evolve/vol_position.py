def position_units(equity, risk_frac, atr, price, mult=2.0):
    if atr <= 0:
        raise ValueError("ATR must be greater than zero")

    risk_amount = equity * risk_frac
    stop_dist = mult * atr
    units = risk_amount / stop_dist

    return units

if __name__ == "__main__":
    try:
        equity = 100000
        risk = 0.02
        atr = 5
        price = 100
        print(f"Units: {position_units(equity, risk, atr, price)}")
    except Exception as e:
        print(f"Error: {e}")
