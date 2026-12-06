double paper_evolve_fitness(double pnl, double drawdown_dur) {
    double base = pnl;
    double pen = drawdown_dur * 0.05; /* paper-only penalty term */
    return base - pen;
}
