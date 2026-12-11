int walk_forward_mean_reversion(int *prices, int n) {
  if (n < 2) return 0;
  int sum = 0;
  for (int i = 0; i < n; i++) sum += prices[i];
  int mean = sum / n;
  return (prices[n-1] < mean) ? 1 : 0;
}
