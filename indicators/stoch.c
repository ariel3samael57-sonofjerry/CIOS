double stoch_filter(double c, double h, double l, double p) {
  if (h == l) return 50.0;
  double k = 100.0 * (c - l) / (h - l);
  if (k < 0.0) k = 0.0;
  if (k > 100.0) k = 100.0;
  return k;
}
double stoch_crossover(double k, double d) {
    static double prev_k = 0, prev_d = 0;
    int cross = (prev_k <= prev_d && k > d) || (prev_k >= prev_d && k < d);
    prev_k = k; prev_d = d;
    return cross ? (k > d ? 1.0 : -1.0) : 0.0;
}
