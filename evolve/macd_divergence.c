int macd_hist_divergence(const double *h, int n) {
	if (n < 4) return 0;
	int bull = (h[n-2] < h[n-3]) && (h[n-1] > h[n-2]);
	int bear = (h[n-2] > h[n-3]) && (h[n-1] < h[n-2]);
	return bull ? 1 : (bear ? -1 : 0);
}
