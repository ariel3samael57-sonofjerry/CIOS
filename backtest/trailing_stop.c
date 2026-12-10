int simulate_trailing_stop(double *prices, int n, double trail_pct) {
  if (n < 2) return 0;
  double peak = prices[0];
  for (int i = 1; i < n; i++) {
    if (prices[i] > peak) peak = prices[i];
    if (prices[i] <= peak * (1.0 - trail_pct)) return i;
  }
  return n - 1;
}
