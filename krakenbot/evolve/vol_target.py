import statistics


def vol_target_size(returns, target_vol=0.10):
    if not returns:
        return 1.0
    realized_vol = statistics.pstdev(returns)
    if realized_vol == 0:
        return 1.0
    return target_vol / realized_vol


if __name__ == "__main__":
    r1 = [0.01, -0.01] * 50
    s1 = vol_target_size(r1, 0.10)
    assert abs(s1 - 0.630) < 1e-3, s1
    assert abs(vol_target_size([0] * 10) - 1.0) < 1e-3
    rv = statistics.pstdev(r1)
    assert abs(rv - 0.1587) < 1e-3, rv
    print("PASS")
