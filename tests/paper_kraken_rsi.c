int walkforward_rsi_stability(const int *prices, int len, int window) {
  if (!prices || len < window * 2) return 0;
  int stable = 1;
  for (int i = window; i < len - window; i += window) {
    int rsi1 = (prices[i] - prices[i - window]) * 100 / (prices[i] + 1);
    int rsi2 = (prices[i + window] - prices[i]) * 100 / (prices[i + window] + 1);
    if ((rsi1 > 70 && rsi2 < 30) || (rsi1 < 30 && rsi2 > 70)) stable = 0;
  }
  return stable;
}
