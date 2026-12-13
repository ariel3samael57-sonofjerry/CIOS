def grid_search_evolve(pop_sizes):
    results = {}
    for p in pop_sizes:
        score = p * 0.1  # placeholder grid eval
        results[p] = score
    return max(results, key=results.get)

if __name__ == "__main__":
    print(grid_search_evolve([8, 16, 32, 64]))
