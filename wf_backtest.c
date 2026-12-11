int wf_backtest_multi_tf(int *prices, int n, int tf) {
  int equity = 10000;
  for (int i = tf; i < n; i += tf) {
    if (prices[i] > prices[i - tf]) equity += (prices[i] - prices[i - tf]);
    else equity -= (prices[i - tf] - prices[i]);
  }
  return equity;
}
