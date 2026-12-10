/* paper-only RSI divergence (no mainnet, no keys) */
int kraken_rsi_div(int *p, int n) {
  if (n < 14) return 0;
  int up = 0, dn = 0;
  for (int i = 1; i < 14; i++) {
    int d = p[i] - p[i-1];
    if (d > 0) up += d; else dn -= d;
  }
  int rsi = 100 - (100 / (1 + (up * 100 / (dn ? dn : 1))));
  return (rsi < 30 || rsi > 70) ? 1 : 0;
}
