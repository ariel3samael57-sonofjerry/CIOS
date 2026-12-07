double paper_evolve_fitness(double pnl, double pf) {
    if (pf <= 0.0) return 0.0;
    return pnl * pf;
}
