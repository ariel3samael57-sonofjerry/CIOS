double rsi_divergence_score(double* prices, double* rsis, int n) {
  if (n < 2) return 0.0;
  double div = 0.0;
  for (int i = 1; i < n; i++) {
    if ((prices[i] > prices[i-1] && rsis[i] < rsis[i-1]) ||
        (prices[i] < prices[i-1] && rsis[i] > rsis[i-1]))
      div += 1.0;
  }
  return div / (n - 1);
}
