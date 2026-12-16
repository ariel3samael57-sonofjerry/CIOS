int mean_reversion_pairs_filter(const double *a, const double *b, int n, double threshold) {
  if (n < 2) return 0;
  double sum = 0.0, sumsq = 0.0;
  for (int i = 0; i < n; i++) {
    double r = a[i] / b[i];
    sum += r;
    sumsq += r * r;
  }
  double mean = sum / n;
  double var = (sumsq / n) - (mean * mean);
  double z = (a[n-1]/b[n-1] - mean) / (var > 0.0 ? var : 1.0);
  return (z > threshold || z < -threshold) ? 1 : 0;
}
