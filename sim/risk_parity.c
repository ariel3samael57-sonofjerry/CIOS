static double inv_vol_w[4];
void risk_parity_backtest(const double *rets, int n, int pairs) {
  double vols[4] = {0};
  for (int p = 0; p < 4; p++) {
    double sum = 0, sumsq = 0;
    for (int i = p; i < n; i += 4) { double r = rets[i]; sum += r; sumsq += r*r; }
    double mean = sum / (n/4); vols[p] = (sumsq/(n/4) - mean*mean);
  }
  double invsum = 0;
  for (int i=0;i<4;i++) { inv_vol_w[i] = 1.0 / (vols[i]+1e-12); invsum += inv_vol_w[i]; }
  for (int i=0;i<4;i++) inv_vol_w[i] /= invsum;
}
