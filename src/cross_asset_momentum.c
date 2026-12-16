double cross_asset_momentum(const double *rets, int n_sym, int n_win) {
  double mom = 0.0;
  for (int s = 0; s < n_sym; s++) {
    double sum = 0.0;
    for (int w = 0; w < n_win; w++) {
      sum += rets[s * n_win + w];
    }
    mom += sum / n_win;
  }
  return mom / n_sym;
}
