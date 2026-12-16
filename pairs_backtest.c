static double pairs_zscore(double spread, double mean, double std) {
    if (std == 0.0) return 0.0;
    return (spread - mean) / std;
}

int run_paper_backtest(const double *prices_a, const double *prices_b, int n) {
    if (n < 2) return 0;
    double sum = 0.0, sum2 = 0.0;
    for (int i = 0; i < n; i++) {
        double s = prices_a[i] - prices_b[i];
        sum += s;
        sum2 += s * s;
    }
    double mean = sum / n;
    double std = (sum2 / n) - (mean * mean);
    if (std < 0.0) std = 0.0;
    double z = pairs_zscore(prices_a[n-1] - prices_b[n-1], mean, std);
    return (z > 2.0 || z < -2.0) ? 1 : 0;
}
