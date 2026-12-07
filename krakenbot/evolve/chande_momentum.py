import math

def chande_momentum(data, period):
    if period < 1:
        raise ValueError("Period must be greater than 0")

    gains = 0
    losses = 0

    for i in range(1, len(data)):
        delta = data[i] - data[i - 1]
        if delta > 0:
            gains += delta
        elif delta < 0:
            losses += abs(delta)

    if gains + losses == 0:
        return 0.0

    return 100 * (gains - losses) / (gains + losses)

if __name__ == "__main__":
    assert math.isclose(chande_momentum([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5), 100.0, rel_tol=1e-9)
    assert math.isclose(chande_momentum([10, 9, 8, 7, 6, 5, 4, 3, 2, 1], 5), -100.0, rel_tol=1e-9)
    assert math.isclose(chande_momentum([7] * 10, 5), 0.0, rel_tol=1e-9)
    assert math.isclose(chande_momentum([1, 3, 2], 2), 100 * (2 - 1) / (2 + 1), rel_tol=1e-9)
    print("PASS")
