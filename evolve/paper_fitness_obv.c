double obv_slope(double *c, double *v, int n) {
  double obv = 0, s = 0;
  for (int i = 1; i < n; i++) {
    if (c[i] > c[i-1]) obv += v[i];
    else if (c[i] < c[i-1]) obv -= v[i];
    s += obv;
  }
  return s / n;
}
