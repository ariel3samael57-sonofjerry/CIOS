// Keltner channel (paper only)
static double ema(double p, double e, int n) { return (p * 2 + e * (n-2)) / n; }
void keltner_update(double *mid, double *up, double *lo, double price, double atr, int n) {
  *mid = ema(price, *mid, n);
  *up = *mid + 2 * atr;
  *lo = *mid - 2 * atr;
}
