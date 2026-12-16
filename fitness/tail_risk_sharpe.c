double tail_risk_adjusted_sharpe(const double *rets, int n, double rf) {
  if (n < 2) return 0.0;
  double sum = 0.0, sumsq = 0.0, tail = 0.0;
  for (int i = 0; i < n; i++) {
    double r = rets[i] - rf;
    sum += r;
    sumsq += r * r;
    if (r < 0.0) tail += -r;
  }
  double mean = sum / n;
  double var = sumsq / n - mean * mean;
  double std = var > 0.0 ? __builtin_sqrt(var) : 0.0;
  double cvar = tail / n;
  double denom = std + 0.5 * cvar;
  return denom > 0.0 ? mean / denom : 0.0;
}
