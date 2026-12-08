import sys


def kelly_fraction(win_prob, win_loss_ratio):
    if not (0 <= win_prob <= 1):
        raise ValueError
    if win_loss_ratio <= 0:
        raise ValueError
    f = win_prob - (1 - win_prob) / win_loss_ratio
    return min(1.0, max(0.0, f))


def position_size(equity, win_prob, win_loss_ratio, cap=0.25, half=False):
    if equity < 0:
        raise ValueError
    f = kelly_fraction(win_prob, win_loss_ratio)
    if half:
        f *= 0.5
    f = min(f, cap)
    return equity * f


def kelly_from_trades(returns):
    if not returns:
        raise ValueError
    positives = [r for r in returns if r > 0]
    negatives = [r for r in returns if r < 0]
    p = len(positives) / len(returns)
    if not positives:
        return 0.0
    if not negatives:
        return p
    avg_win = sum(positives) / len(positives)
    avg_loss = abs(sum(negatives) / len(negatives))
    return kelly_fraction(p, avg_win / avg_loss)


if __name__ == "__main__":
    assert abs(kelly_fraction(0.6, 2.0) - 0.4) <= 1e-9
    assert abs(kelly_fraction(0.5, 1.0) - 0.0) <= 1e-9
    assert abs(kelly_fraction(0.4, 1.0) - 0.0) <= 1e-9
    assert abs(kelly_fraction(1.0, 2.0) - 1.0) <= 1e-9
    assert abs(position_size(10000, 0.6, 2.0) - 2500.0) <= 1e-9
    assert abs(position_size(10000, 0.6, 2.0, cap=1.0, half=True) - 2000.0) <= 1e-9
    assert abs(kelly_from_trades([0.1, -0.05, 0.1, -0.05]) - 0.25) <= 1e-9
    assert abs(kelly_from_trades([0.1, 0.2]) - 1.0) <= 1e-9
    assert abs(kelly_from_trades([-0.1, -0.2]) - 0.0) <= 1e-9
    try:
        kelly_fraction(1.1, 1.0)
    except ValueError:
        pass
    try:
        kelly_fraction(0.5, 0)
    except ValueError:
        pass
    try:
        position_size(-1, 0.5, 1.0)
    except ValueError:
        pass
    try:
        kelly_from_trades([])
    except ValueError:
        pass
    print("PASS")
