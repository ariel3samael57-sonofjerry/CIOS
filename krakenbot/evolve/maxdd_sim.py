def maxdd_sim(returns):
    if not returns:
        return (0.0, 0)
    equity = 1.0
    peak = 1.0
    max_dd = 0.0
    trough_idx = 0
    for i, r in enumerate(returns):
        equity *= (1 + r)
        if equity > peak:
            peak = equity
        dd = (peak - equity) / peak if peak > 0 else 0.0
        if dd > max_dd:
            max_dd = dd
            trough_idx = i
    return (max_dd, trough_idx)

if __name__ == "__main__":
    assert abs(maxdd_sim([0.10, -0.10])[0] - 0.10) < 1e-9
    assert maxdd_sim([0.10, -0.10])[1] == 1
    assert maxdd_sim([0.05, 0.05]) == (0.0, 0)
    assert maxdd_sim([-0.5]) == (0.5, 0)
    assert maxdd_sim([]) == (0.0, 0)
    print("PASS")
