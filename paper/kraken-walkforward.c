/* paper kraken walk-forward mean-reversion */
int kraken_walkforward(double *prices, int n) {
  if (!prices || n < 2) return 0;
  double mean = 0.0;
  for (int i = 0; i < n; i++) mean += prices[i];
  mean /= n;
  int signals = 0;
  for (int i = 1; i < n; i++)
    if ((prices[i-1] > mean && prices[i] < mean) ||
        (prices[i-1] < mean && prices[i] > mean)) signals++;
  return signals;
}
