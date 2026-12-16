double equity_smoothness_score(const double *eq, size_t n) {
  if (n < 3) return 0.0;
  double sum = 0.0;
  for (size_t i = 2; i < n; ++i) {
    double d1 = eq[i-1] - eq[i-2];
    double d2 = eq[i] - eq[i-1];
    double jerk = d2 - d1;
    sum += jerk * jerk;
  }
  return sum / (n - 2);
}
