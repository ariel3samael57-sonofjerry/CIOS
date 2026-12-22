int macd_hist_cross(double *h, int n) {
	for (int i = 1; i < n; i++)
		if ((h[i-1] < 0 && h[i] > 0) || (h[i-1] > 0 && h[i] < 0))
			return i;
	return -1;
}
