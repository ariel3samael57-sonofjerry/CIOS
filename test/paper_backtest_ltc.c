int paper_backtest_ltc_ma(const int *prices, int n, int fast, int slow) {
  if (n < slow) return 0;
  long sf = 0, ss = 0;
  for (int i = n - fast; i < n; i++) sf += prices[i];
  for (int i = n - slow; i < n; i++) ss += prices[i];
  int cross = (sf / fast > ss / slow) ? 1 : 0;
  return cross;
}
