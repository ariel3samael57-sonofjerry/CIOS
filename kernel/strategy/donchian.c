int donchian_breakout(const double *hi, const double *lo, int n, int len) {
  if (len < n) return 0;
  double up = hi[0], dn = lo[0];
  for (int i = 1; i < n; i++) {
    if (hi[i] > up) up = hi[i];
    if (lo[i] < dn) dn = lo[i];
  }
  if (hi[n-1] > up) return 1;
  if (lo[n-1] < dn) return -1;
  return 0;
}
