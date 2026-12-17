int macd_hist_cross(const double *h, int n) {
	if (n < 2) return 0;
	if (h[n-2] <= 0 && h[n-1] > 0) return 1;
	if (h[n-2] >= 0 && h[n-1] < 0) return -1;
	return 0;
}
