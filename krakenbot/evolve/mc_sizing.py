import random

def simulate_sizing(pool, size_frac, n_paths, horizon, seed):
    if size_frac < 0 or size_frac > 2:
        raise ValueError("size_frac must be between 0 and 2")
    if not pool:
        raise ValueError("pool cannot be empty")

    rng = random.Random(seed)
    results = []

    for _ in range(n_paths):
        equity = 1.0
        for _ in range(horizon):
            r = rng.choice(pool)
            equity *= (1 + size_frac * r)
        results.append(equity)

    mean_final = sum(results) / len(results)
    median_final = sorted(results)[len(results) // 2]
    ruin_frac = sum(1 for r in results if r < 0.5) / len(results)

    return {
        "mean_final": mean_final,
        "median_final": median_final,
        "ruin_frac": ruin_frac
    }

if __name__ == "__main__":
    # Self-test cases
    assert simulate_sizing([0.0], 1.0, 5, 10, 1) == {'mean_final': 1.0, 'median_final': 1.0, 'ruin_frac': 0.0}
    assert simulate_sizing([-1.0], 1.0, 5, 10, 1) == {'mean_final': 0.0, 'median_final': 0.0, 'ruin_frac': 1.0}
    assert simulate_sizing([0.0, -1.0], 1.0, 5, 10, 1) == {'mean_final': 0.5, 'median_final': 0.5, 'ruin_frac': 0.5}
    assert simulate_sizing([0.0], 0.5, 5, 10, 1) == {'mean_final': 1.25, 'median_final': 1.25, 'ruin_frac': 0.0}
    assert simulate_sizing([0.0], 1.5, 5, 10, 1) == {'mean_final': 1.75, 'median_final': 1.75, 'ruin_frac': 0.0}
    print("PASS")
