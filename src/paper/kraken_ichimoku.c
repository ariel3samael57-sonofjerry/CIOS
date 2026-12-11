int ichimoku_cloud_filter(int tenkan, int kijun, int senkou_a, int senkou_b, int close) {
  if (close > senkou_a && close > senkou_b && tenkan > kijun) return 1;
  if (close < senkou_a && close < senkou_b && tenkan < kijun) return -1;
  return 0;
}
