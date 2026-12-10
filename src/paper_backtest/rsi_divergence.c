double rsi_divergence(const double *price, const double *rsi, int n) {
  if (n < 3) return 0.0;
  int ph = 0, rh = 0, pl = 0, rl = 0;
  for (int i = 1; i < n-1; ++i) {
    if (price[i] > price[i-1] && price[i] > price[i+1]) ph = i;
    if (rsi[i] > rsi[i-1] && rsi[i] > rsi[i+1]) rh = i;
    if (price[i] < price[i-1] && price[i] < price[i+1]) pl = i;
    if (rsi[i] < rsi[i-1] && rsi[i] < rsi[i+1]) rl = i;
  }
  if (ph && rh && price[ph] > price[rh == ph ? 0 : rh] && rsi[ph] < rsi[rh]) return -1.0;
  if (pl && rl && price[pl] < price[rl == pl ? 0 : rl] && rsi[pl] > rsi[rl]) return 1.0;
  return 0.0;
}
