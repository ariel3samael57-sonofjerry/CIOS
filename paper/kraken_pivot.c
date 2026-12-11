/* paper kraken: pivot breakout backtest (freestanding C11) */
static double pivot(double h, double l, double c) { return (h + l + c) / 3.0; }
static int breakout(double p, double close, double thresh) { return close > p + thresh; }
int kraken_backtest(double *ohlc, int n, double thresh) {
  int wins = 0;
  for (int i = 3; i < n; i += 4) {
    double p = pivot(ohlc[i-3], ohlc[i-2], ohlc[i-1]);
    if (breakout(p, ohlc[i], thresh)) wins++;
  }
  return wins;
}
