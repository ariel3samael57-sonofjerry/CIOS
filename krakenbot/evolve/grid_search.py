"""Paper-only position sizing grid search (stdlib only)."""
import itertools

def grid_search(fitness, ranges):
    best = None
    for combo in itertools.product(*ranges):
        score = fitness(combo)
        if best is None or score > best[0]:
            best = (score, combo)
    return best

def paper_fitness(sizing):
    return -abs(sizing[0] - 0.05)

if __name__ == "__main__":
    res = grid_search(paper_fitness, [[0.01, 0.05, 0.1]])
    print(res)
