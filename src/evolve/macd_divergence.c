int macd_hist_divergence(const double *h, int n) {
    if (n < 2) return 0;
    int s = (h[n-2] > 0) - (h[n-2] < 0);
    int e = (h[n-1] > 0) - (h[n-1] < 0);
    return s != e && s != 0 && e != 0;
}
