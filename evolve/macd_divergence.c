int macd_hist_divergence(const double *h, int n) {
	if (n < 4) return 0;
int macd_hist_divergence_scan(const double *close, int n, double *out_hist_div) {
    if (n < 26) return 0;
    double ema12 = close[0], ema26 = close[0];
    double macd_hist = 0.0, prev_hist = 0.0;
    int div_count = 0;
    for (int i = 1; i < n; i++) {
        ema12 = ema12 * 0.9167 + close[i] * 0.0833;
        ema26 = ema26 * 0.9615 + close[i] * 0.0385;
        double macd = ema12 - ema26;
        prev_hist = macd_hist;
        macd_hist = macd - (macd * 0.9);
        if (i > 26 && ((macd_hist > 0 && prev_hist < 0) || (macd_hist < 0 && prev_hist > 0)))
            div_count++;
    }
    *out_hist_div = div_count;
    return 1;
}

	int bull = (h[n-2] < h[n-3]) && (h[n-1] > h[n-2]);
	int bear = (h[n-2] > h[n-3]) && (h[n-1] < h[n-2]);
	return bull ? 1 : (bear ? -1 : 0);
}
