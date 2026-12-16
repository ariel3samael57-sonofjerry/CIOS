int ichimoku_cloud_breakout(const double *high, const double *low, const double *close, int n, double *out) {
  if (n < 52) return 0;
  double tenkan = (high[n-9] + low[n-9]) / 2.0;
  double kijun = (high[n-26] + low[n-26]) / 2.0;
  double span_a = (tenkan + kijun) / 2.0;
  double span_b = (high[n-52] + low[n-52]) / 2.0;
  double close_now = close[n-1];
  if (close_now > span_a && close_now > span_b && span_a > span_b) {
    out[0] = 1.0;
  } else {
    out[0] = 0.0;
  }
  return 1;
}
