def grid_search(param_grid, score_fn):
    if not param_grid:
        return {}, score_fn({})

    keys = sorted(param_grid.keys())
    best_params = {}
    best_score = float('-inf')

    for values in itertools.product(*(param_grid[key] for key in keys)):
        params = {key: value for key, value in zip(keys, values)}
        score = score_fn(params)

        if score > best_score:
            best_score = score
            best_params = params

    return best_params, best_score

if __name__ == "__main__":
    import itertools

    def score(params):
        return params['a'] * params['b']

    param_grid = {'a': [1, 2], 'b': [10, 20]}
    best_params, best_score = grid_search(param_grid, score)
    print(f"Best parameters: {best_params}")
    print(f"Best score: {best_score}")
    assert best_params == {'a': 2, 'b': 20}
    assert best_score == 40
    print("PASS")
