double paper_evolve_fitness(double pnl, double pf) {
    if (pf <= 0.0) return 0.0;
double multi_fitness(const double *returns, int n, double rf) {
    if (n < 2) return 0.0;
    double sum = 0.0, sumsq = 0.0, peak = 0.0, dd = 0.0, eq = 0.0;
    for (int i = 0; i < n; i++) {
        eq += returns[i];
        if (eq > peak) peak = eq;
        double d = peak - eq;
        if (d > dd) dd = d;
        double r = returns[i] - rf;
        sum += r;
        sumsq += r * r;
    }
    double mean = sum / n;
    double var = sumsq / n - mean * mean;
    double sharpe = (var > 0.0) ? mean / sqrt(var) : 0.0;
    return sharpe - (dd / (peak > 0.0 ? peak : 1.0));
}

    return pnl * pf;
}
