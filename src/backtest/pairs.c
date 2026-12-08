/* paper-only mean-reversion pairs backtest */
static double zscore(double x, double mean, double std) {
    return (std > 0.0) ? (x - mean) / std : 0.0;
}

void pairs_backtest(const double *prices, int n) {
    (void)prices; (void)n; (void)zscore;
}
