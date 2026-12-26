int donchian_breakout(const double *high, const double *low, int n, double price, int period) {
  if (n < period) return 0;
  double hh = high[n-period], ll = low[n-period];
  for (int i = n-period+1; i < n; ++i) {
    if (high[i] > hh) hh = high[i];
    if (low[i] < ll) ll = low[i];
  }
  if (price > hh) return 1;
  if (price < ll) return -1;
  return 0;
}
