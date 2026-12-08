double cios_cov_shrink(double *cov, double shrink, size_t n) {
  double t = 0.0;
  for (size_t i = 0; i < n; i++) {
    for (size_t j = 0; j < n; j++) {
      size_t idx = i * n + j;
      double v = cov[idx];
      double d = (i == j) ? 1.0 : 0.0;
      cov[idx] = (1.0 - shrink) * v + shrink * d;
      if (i == j) t += cov[idx];
    }
  }
  return t / n;
}
