double cios_beta(double *r, double *b, size_t n, size_t w) {
  if (n < w || w < 2) return 0.0;
  double sx=0, sy=0, sxy=0, sx2=0;
  for (size_t i = n-w; i < n; ++i) {
    sx += b[i]; sy += r[i];
    sxy += b[i]*r[i]; sx2 += b[i]*b[i];
  }
  double cov = sxy - sx*sy/w;
  double var = sx2 - sx*sx/w;
  return var > 0 ? cov/var : 0.0;
}
