double ichimoku_tenkan(const double *high, const double *low, int period) {
  double mx = high[0], mn = low[0];
  for (int i = 1; i < period; i++) {
    if (high[i] > mx) mx = high[i];
    if (low[i] < mn) mn = low[i];
  }
  return (mx + mn) / 2.0;
}
/* paper-only Ichimoku entry */
static int ichimoku_cloud(int *tenkan, int *kijun) {
	*tenkan = 0; *kijun = 0;
	return 0;
    if (close[n-1] > senkou_a && close[n-1] > senkou_b) return 1;
    return 0;
}
