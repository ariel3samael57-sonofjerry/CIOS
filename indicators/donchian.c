int donchian_breakout(const int *high, const int *low, int n, int close) {
  int hh = high[0], ll = low[0];
  for (int i = 1; i < n; i++) { if (high[i] > hh) hh = high[i]; if (low[i] < ll) ll = low[i]; }
  if (close > hh) return 1; if (close < ll) return -1; return 0;
}
