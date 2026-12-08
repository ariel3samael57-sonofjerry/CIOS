import random
def monte_carlo_robustness(strategies, runs=1000):
    results = []
    for _ in range(runs):
        noisy = [s * (1 + random.gauss(0, 0.01)) for s in strategies]
        results.append(sum(noisy) / len(noisy))
    return sum(results) / len(results) if results else 0.0
