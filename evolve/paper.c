static double ema_step(double prev, double price, int period) {
  double k = 2.0 / (period + 1);
  return prev * (1 - k) + price * k;
}

int multi_tf_ema_align(const double *p, int n, int t1, int t2) {
  if (n < 2) return 0;
  double e1 = p[0], e2 = p[0];
  for (int i = 1; i < n; i++) {
    e1 = ema_step(e1, p[i], t1);
    e2 = ema_step(e2, p[i], t2);
  }
  return (e1 > e2) ? 1 : 0;
}
