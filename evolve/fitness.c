double cios_fitness_tx(double base, double cost) {
    if (cost < 0.0) cost = 0.0;
    return base * (1.0 / (1.0 + cost));
}
double cios_fitness(double sharpe, double sortino, double w) {
    if (w < 0.0) w = 0.0;
    if (w > 1.0) w = 1.0;
    return sharpe * w + sortino * (1.0 - w);
}
double paper_evolve_fitness(double pnl, double pf) {
    if (pf <= 0.0) return 0.0;
static inline uint64_t fitness_weight(uint64_t base, uint64_t duration, uint64_t penalty) {
    if (duration > 1000) {
        uint64_t p = (duration - 1000) * penalty / 1000;
        return base > p ? base - p : 0;
    }
    return base;
}

    return pnl * pf;
}
