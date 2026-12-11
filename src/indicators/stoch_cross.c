int stoch_crossover(const double *high, const double *low, const double *close, int n, int k_period, int d_period, int *cross_up) {
  if (n < k_period) return 0;
  double hh = high[n-1], ll = low[n-1];
  for (int i = 1; i < k_period; i++) {
    if (high[n-i] > hh) hh = high[n-i];
    if (low[n-i] < ll) ll = low[n-i];
  }
  double k = (close[n-1] - ll) / (hh - ll) * 100.0;
  double d = k; /* SMA stub for paper */
  *cross_up = (k > d) ? 1 : 0;
  return 1;
}
