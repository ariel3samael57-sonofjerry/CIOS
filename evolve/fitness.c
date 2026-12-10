double paper_evolve_fitness(double pnl, double pf) {
    if (pf <= 0.0) return 0.0;
double evolve_fitness(double pf, double wr, double base) {
    if (pf < 0.0) pf = 0.0;
    if (wr < 0.0) wr = 0.0;
    if (wr > 1.0) wr = 1.0;
    return base * 0.5 + pf * 0.3 + wr * 0.2;
}

    return pnl * pf;
}
