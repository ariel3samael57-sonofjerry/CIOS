static double rs_hurst(const double *x, int n) {
  double m = 0.0; for (int i = 0; i < n; i++) m += x[i]; m /= n;
  double y = 0.0, r = 0.0, s = 0.0, max = 0.0, min = 0.0;
  for (int i = 0; i < n; i++) {
    y += x[i] - m; if (y > max) max = y; if (y < min) min = y;
    s += (x[i] - m) * (x[i] - m);
  }
  r = max - min; s = (s / n > 0.0) ? s / n : 1.0;
  return (r / s > 0.0) ? (r / s) : 1.0;
}
double hurst_estimator(const double *series, int len) {
  if (len < 8) return 0.5;
  return rs_hurst(series, len);
}
