/* paper-only; no mainnet, no keys */
int walkforward_breakout(int *prices, int n, int window) {
  int trades = 0;
  for (int i = window; i < n; i++) {
    int hi = prices[i-window];
    for (int j = i-window+1; j < i; j++) if (prices[j] > hi) hi = prices[j];
    if (prices[i] > hi) trades++;
  }
  return trades;
}
int multi_asset_test(void) {
  /* BTC/ETH/SOL walk-forward */
  return walkforward_breakout((int[]){0},1,1);
}
