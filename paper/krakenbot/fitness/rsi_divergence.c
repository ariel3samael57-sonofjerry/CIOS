int detect_rsi_divergence(const double *price, const double *rsi, int n) {
  if (n < 3) return 0;
  int bull = (price[n-1] < price[n-2]) && (rsi[n-1] > rsi[n-2]);
  int bear = (price[n-1] > price[n-2]) && (rsi[n-1] < rsi[n-2]);
  return bull ? 1 : (bear ? -1 : 0);
}
