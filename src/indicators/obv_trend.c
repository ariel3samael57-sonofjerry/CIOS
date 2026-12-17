int obv_trend_filter(const long *close, const long *vol, int n) {
  long obv = 0;
  for (int i = 1; i < n; ++i) {
    if (close[i] > close[i-1]) obv += vol[i];
    else if (close[i] < close[i-1]) obv -= vol[i];
  }
  return obv > 0 ? 1 : 0;
}
