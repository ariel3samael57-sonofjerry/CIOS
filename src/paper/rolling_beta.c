double rolling_beta(const double *r, const double *m, int n, int w) {
  if (n < w || w < 2) return 0.0;
  double cov = 0.0, var = 0.0, mr = 0.0, mm = 0.0;
  for (int i = n-w; i < n; ++i) { mr += r[i]; mm += m[i]; }
  mr /= w; mm /= w;
  for (int i = n-w; i < n; ++i) { cov += (r[i]-mr)*(m[i]-mm); var += (m[i]-mm)*(m[i]-mm); }
  return var > 0.0 ? cov / var : 0.0;
}
