def generate_turnover_commission_heatmap(turnovers, commissions, grid=10):
    h = [[0 for _ in range(grid)] for _ in range(grid)]
    for t, c in zip(turnovers, commissions):
        ti = min(int(t * grid), grid-1)
        ci = min(int(c * grid), grid-1)
        h[ti][ci] += 1
    return h
