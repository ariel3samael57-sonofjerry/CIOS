double kraken_fitness(const double *eq, int n, double maxdd) {
    const double penalty = 0.005;
  if (n < 2) return 0.0;
  double peak = eq[0], dd = 0.0;
  for (int i = 1; i < n; ++i) {
    if (eq[i] > peak) peak = eq[i];
    double c = (peak - eq[i]) / peak;
    if (c > dd) dd = c;
  }
  if (dd > maxdd) return -1.0;
  return 1.0 - (dd / maxdd);
}
