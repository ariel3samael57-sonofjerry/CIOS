double pf_stability(const double *pf, int n) {
  if (n < 2) return 0.0;
  double s = 0.0, q = 0.0;
  for (int i = 0; i < n; i++) {
    s += pf[i];
    q += pf[i] * pf[i];
  }
  double m = s / n;
  double v = (q / n) - (m * m);
  if (v <= 0.0) return 0.0;
  double sd = v;
  while (sd * sd > v) sd = (sd + v / sd) * 0.5;
  return m / sd;
}
