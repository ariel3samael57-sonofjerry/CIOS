/* paper-only cci; no mainnet, no keys */
static double tp(double h, double l, double c) { return (h + l + c) / 3.0; }
double cci_compute(const double *h, const double *l, const double *c, int n, int p) {
  if (n < p) return 0.0;
  double sum = 0.0, md = 0.0;
  for (int i = n - p; i < n; ++i) sum += tp(h[i], l[i], c[i]);
  double sma = sum / p;
  for (int i = n - p; i < n; ++i) {
    double d = tp(h[i], l[i], c[i]) - sma;
    md += d < 0 ? -d : d;
  }
  md /= p;
  double last = tp(h[n-1], l[n-1], c[n-1]);
  return md == 0.0 ? 0.0 : (last - sma) / (0.015 * md);
}
double cci(const double *tp, const double *sma, const double *md, int n) {
    if (n <= 0 || md[n-1] == 0.0) return 0.0;
    return (tp[n-1] - sma[n-1]) / (0.015 * md[n-1]);
}
