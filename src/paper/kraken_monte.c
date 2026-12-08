double kraken_monte_drawdown(const double *rets, int n, int sims, unsigned *seed) {
  double maxdd = 0.0;
  for (int s = 0; s < sims; s++) {
    double bal = 1.0, peak = 1.0, dd = 0.0;
    for (int i = 0; i < n; i++) {
      unsigned r = *seed = *seed * 1103515245U + 12345U;
      double ret = rets[i % n] * ((r % 2000) - 1000) / 100000.0;
      bal *= (1.0 + ret);
      if (bal > peak) peak = bal;
      double cdd = (peak - bal) / peak;
      if (cdd > dd) dd = cdd;
    }
    if (dd > maxdd) maxdd = dd;
  }
  return maxdd;
}
