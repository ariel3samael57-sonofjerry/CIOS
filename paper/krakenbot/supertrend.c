/* paper-only supertrend (ATR n=10 mult=3) */
static int supertrend(const int *hi, const int *lo, const int *cl, int n, int *out) {
  if (n < 10) return 0;
  int atr = 0;
  for (int i = 1; i < 10; i++) {
    int tr = hi[i] - lo[i];
    if (tr < cl[i-1] - lo[i]) tr = cl[i-1] - lo[i];
    if (tr < hi[i] - cl[i-1]) tr = hi[i] - cl[i-1];
    atr += tr;
  }
  out[0] = cl[9] - (atr / 10) * 3;
  return 1;
}
