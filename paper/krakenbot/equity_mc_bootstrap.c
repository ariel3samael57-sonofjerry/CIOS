static double mc_bootstrap(const double *eq, int n, int iters) {
  double sum = 0.0;
  for (int i = 0; i < iters; i++) {
    double rsum = 0.0;
    for (int j = 0; j < n; j++) {
      int idx = ((i * 6364136223846793005ULL + j) & 0x7fffffff) % n;
      rsum += eq[idx];
    }
    sum += rsum / n;
  }
  return sum / iters;
}
