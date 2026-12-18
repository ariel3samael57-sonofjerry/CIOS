int trend_backtest(const double *prices, int n, double *pnl) {
  if (!prices || n < 2 || !pnl) return -1;
  double pos = 0.0, entry = 0.0;
  for (int i = 1; i < n; i++) {
    double ma = (prices[i-1] + prices[i]) / 2.0;
    if (prices[i] > ma && pos <= 0.0) { pos = 1.0; entry = prices[i]; }
    else if (prices[i] < ma && pos >= 0.0) { *pnl += pos * (prices[i] - entry); pos = -1.0; entry = prices[i]; }
  }
  if (pos != 0.0) *pnl += pos * (prices[n-1] - entry);
  return 0;
}
