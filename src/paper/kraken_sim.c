int donchian_breakout(int *high, int *low, int n, int price) {
  int dh = high[0];
  int dl = low[0];
  for (int i = 1; i < n; i++) {
    if (high[i] > dh) dh = high[i];
    if (low[i] < dl) dl = low[i];
  }
  if (price > dh) return 1;
  if (price < dl) return -1;
  return 0;
}
