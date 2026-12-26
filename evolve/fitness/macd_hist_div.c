static int macd_hist_divergence(const double *macd_hist, int len) {
	if (len < 4) return 0;
	int bull = (macd_hist[len-3] < 0 && macd_hist[len-2] < macd_hist[len-3] &&
	            macd_hist[len-1] > macd_hist[len-2]);
	int bear = (macd_hist[len-3] > 0 && macd_hist[len-2] > macd_hist[len-3] &&
	            macd_hist[len-1] < macd_hist[len-2]);
	return bull ? 1 : (bear ? -1 : 0);
}
