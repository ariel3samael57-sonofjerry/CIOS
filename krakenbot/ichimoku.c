double ichimoku_tenkan(const double *high, const double *low, int period) {
  double mx = high[0], mn = low[0];
int ichimoku_signal(double *high, double *low, double *close, int n, double *tenkan, double *kijun) {
    if (n < 52) return 0;
    double t9 = (max(high, 9) + min(low, 9)) / 2;
    double k26 = (max(high, 26) + min(low, 26)) / 2;
    double span_a = (t9 + k26) / 2;
    double span_b = (max(high, 52) + min(low, 52)) / 2;
    *tenkan = t9;
    *kijun = k26;
    if (close[n-1] > span_a && close[n-1] > span_b && t9 > k26) return 1;
    if (close[n-1] < span_a && close[n-1] < span_b && t9 < k26) return -1;
    return 0;
}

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
