int macd_hist_divergence(const double *h, int n) {
    if (n < 4) return 0;
    return (h[n-1] > 0 && h[n-2] < 0 && h[n-3] < h[n-4]) ||
           (h[n-1] < 0 && h[n-2] > 0 && h[n-3] > h[n-4]);
}
