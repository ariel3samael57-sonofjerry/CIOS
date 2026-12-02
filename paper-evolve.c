double paper_evolve_fitness(double base, double max_dd) {
    if (max_dd < 0.0) max_dd = 0.0;
    if (max_dd > 1.0) max_dd = 1.0;
    return base * (1.0 - 0.3 * max_dd);
}
