double tail_risk_adjusted_sortino(double *rets, int n, double mar) {
  double sum_down = 0.0, sum_ret = 0.0;
  int down = 0;
  for (int i = 0; i < n; i++) {
    double d = rets[i] - mar;
    sum_ret += rets[i];
    if (d < 0.0) {
      sum_down += d * d;
      down++;
    }
  }
  double avg = sum_ret / n;
  double dstd = down > 0 ? sqrt(sum_down / down) : 0.0;
  double tail = dstd * (1.0 + 0.05 * (down / (double)n));
  return tail > 0.0 ? (avg - mar) / tail : 0.0;
}
