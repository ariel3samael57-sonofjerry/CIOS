int aroon_osc(int *high, int *low, int n, int period) {
  int since_high = 0, since_low = 0;
  for (int i = n - period; i < n; i++) {
    if (high[i] >= high[n-1]) since_high = n - i;
    if (low[i] <= low[n-1]) since_low = n - i;
  }
  int up = ((period - since_high) * 100) / period;
  int down = ((period - since_low) * 100) / period;
  return up - down;
}
