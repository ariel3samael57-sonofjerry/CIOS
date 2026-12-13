double cios_max_drawdown(const double *equity, size_t n) {
    if (!equity || n == 0) return 0.0;
/* paper-only drawdown duration metric */
double fitness_drawdown_duration(int paper_mode, double peak, double trough, int bars) {
    if (!paper_mode) return 0.0;
    if (peak <= 0.0) return 0.0;
    return (peak - trough) / peak * (double)bars;
}

    double peak = equity[0];
    double max_dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double dd = peak - equity[i];
        if (dd > max_dd) max_dd = dd;
    }
    return max_dd;
}
