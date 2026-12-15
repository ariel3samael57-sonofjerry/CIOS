int kraken_bollinger_squeeze(int *closes, int n, int period) {
  if (n < period) return 0;
  long sum = 0, sq = 0;
  for (int i = n-period; i < n; i++) sum += closes[i];
  long ma = sum / period;
  for (int i = n-period; i < n; i++) {
    long d = closes[i] - ma;
    sq += d * d;
  }
  long std = sq / period;
  long width = (ma * 4 * std) / 10000; /* approx 2*std band width */
  return width < (ma / 50); /* squeeze if narrow */
}
