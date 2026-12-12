static int vol_breakout_15m(double *closes, int n, double k) {
  if (n < 20) return 0;
  double sum = 0.0, sq = 0.0;
  for (int i = n-20; i < n; i++) { sum += closes[i]; sq += closes[i]*closes[i]; }
  double mean = sum/20.0;
  double std = (sq/20.0 - mean*mean);
  std = std > 0.0 ? std : 0.0;
  double atr = std * 0.5;
  double hi = closes[n-2] + k * atr;
  double lo = closes[n-2] - k * atr;
  if (closes[n-1] > hi) return 1;
  if (closes[n-1] < lo) return -1;
  return 0;
}
