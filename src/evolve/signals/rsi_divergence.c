int detect_rsi_divergence(const double *price, const double *rsi, int len) {
  if (len < 3) return 0;
  for (int i = 2; i < len; ++i) {
    if (price[i] > price[i-2] && rsi[i] < rsi[i-2]) return 1;
    if (price[i] < price[i-2] && rsi[i] > rsi[i-2]) return -1;
  }
  return 0;
}
