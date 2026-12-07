int macd_hist_xover(const double *h, int n) {
    if (n < 2) return 0;
    return (h[n-2] <= 0 && h[n-1] > 0) || (h[n-2] >= 0 && h[n-1] < 0);
}
