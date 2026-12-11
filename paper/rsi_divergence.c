int cios_rsi_divergence(double *close, int n) {
  if (n < 14) return 0;
  double avg_gain = 0, avg_loss = 0;
  for (int i = 1; i < 15; i++) {
    double d = close[i] - close[i-1];
    if (d > 0) avg_gain += d; else avg_loss -= d;
  }
  double rs = avg_gain / (avg_loss ? avg_loss : 1);
  double rsi = 100 - 100 / (1 + rs);
  return (rsi < 30) ? 1 : (rsi > 70) ? -1 : 0;
}
