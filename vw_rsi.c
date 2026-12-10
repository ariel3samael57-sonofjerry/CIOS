double vw_rsi(const double *p, const double *v, int n) {
  if (n < 2) return 50.0;
  double up = 0, dn = 0, wv = 0;
  for (int i = 1; i < n; i++) {
    double d = p[i] - p[i-1];
    double w = v[i];
    if (d > 0) up += d * w; else dn -= d * w;
    wv += w;
  }
  if (wv == 0) return 50.0;
  double rs = (dn == 0) ? 100 : (up / dn);
  return 100 - (100 / (1 + rs));
}
