void ichimoku_cloud_filter(void) {
	/* paper stub */
}
int ichimoku_cloud_filter(const double *high, const double *low, const double *close, int n) {
  if (n < 52) return 0;
  double tenkan = (high[n-9] + low[n-9]) / 2;
  double kijun = (high[n-26] + low[n-26]) / 2;
  double span_a = (tenkan + kijun) / 2;
  double span_b = (high[n-52] + low[n-52]) / 2;
  double chikou = close[n-26];
  if (close[n-1] > span_a && close[n-1] > span_b && chikou > close[n-27]) return 1;
  return 0;
}
