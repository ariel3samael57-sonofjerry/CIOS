import random
import statistics


def simulate_sizing(pool, size_frac, n_paths, horizon, seed):
    """
    Monte‑Carlo simulation of position sizing.

    Args:
        pool (list[float]): list of possible returns (e.g., [-0.5, 0.2]).
        size_frac (float): fraction of equity to risk per trade (0 ≤ size_frac ≤ 2).
        n_paths (int): number of simulated paths.
        horizon (int): number of trades per path.
        seed (int): random seed for reproducibility.

    Returns:
        dict: {"mean_final": float, "median_final": float, "ruin_frac": float}
    """
    if not pool:
        raise ValueError("pool must not be empty")
    if not (0 <= size_frac <= 2):
        raise ValueError("size_frac must be between 0 and 2 inclusive")

    rng = random.Random(seed)
    finals = []
    for _ in range(n_paths):
        equity = 1.0
        for _ in range(horizon):
            r = rng.choice(pool)
            equity *= (1 + size_frac * r)
        finals.append(equity)

    mean_final = sum(finals) / n_paths
    median_final = statistics.median(finals)
    ruin_frac = sum(1 for v in finals if v < 0.5) / n_paths
    return {"mean_final": mean_final, "median_final": median_final, "ruin_frac": ruin_frac}


if __name__ == "__main__":
    # Vector 1: zero return pool
    res1 = simulate_sizing([0.0], 1.0, 5, 10, 1)
    assert abs(res1["mean_final"] - 1.0) < 1e-12
    assert abs(res1["median_final"] - 1.0) < 1e-12
    assert abs(res1["ruin_frac"] - 0.0) < 1e-12

    # Vector 2: always -1 return pool
    res2 = simulate_sizing([-1.0], 1.0, 5, 10, 1)
    assert abs(res2["mean_final"] - 0.0) < 1e-12
    assert abs(res2["median_final"] - 0.0) < 1e-12
    assert abs(res2["ruin_frac"] - 1.0) < 1e-12

    # Vector 3: deterministic with same seed
    res3a = simulate_sizing([0.0, -1.0], 1.0, 5, 10, 42)
    res3b = simulate_sizing([0.0, -1.0], 1.0, 5, 10, 42)
    assert res3a == res3b

    # Vector 4: size_frac bounds
    try:
        simulate_sizing([0.0], -0.1, 5, 10, 1)
        raise AssertionError("Expected ValueError for size_frac < 0")
    except ValueError:
        pass
    try:
        simulate_sizing([0.0], 2.1, 5, 10, 1)
        raise AssertionError("Expected ValueError for size_frac > 2")
    except ValueError:
        pass

    # Vector 5: empty pool
    try:
        simulate_sizing([], 1.0, 5, 10, 1)
        raise AssertionError("Expected ValueError for empty pool")
    except ValueError:
        pass

    print("PASS")
