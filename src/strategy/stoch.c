double cios_stoch_k(const double *close, const double *high, const double *low, int n, int period) {
  if (n < period || period < 1) return 50.0;
  double minl = low[n-1], maxh = high[n-1];
  for (int i = n - period; i < n; ++i) {
    if (low[i] < minl) minl = low[i];
    if (high[i] > maxh) maxh = high[i];
  }
  if (maxh == minl) return 50.0;
  return 100.0 * (close[n-1] - minl) / (maxh - minl);
}
