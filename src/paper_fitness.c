double paper_fitness(double base, double turnover) {
    const double penalty = 0.05 * turnover;
static double max_drawdown(const double *equity, size_t n) {
    double peak = equity[0], dd = 0.0;
    for (size_t i = 1; i < n; i++) {
        if (equity[i] > peak) peak = equity[i];
        double d = (peak - equity[i]) / peak;
        if (d > dd) dd = d;
    }
    return dd;
}

double calmar_ratio(const double *equity, size_t n, double ann_return) {
    double mdd = max_drawdown(equity, n);
    return (mdd > 0.0) ? ann_return / mdd : 0.0;
}

    return base - penalty;
}
