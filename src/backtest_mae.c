double max_adverse_excursion(const double *equity, int n) {
  double mae = 0.0;
  double peak = equity[0];
  for (int i = 1; i < n; i++) {
    if (equity[i] > peak) peak = equity[i];
    double dd = peak - equity[i];
    if (dd > mae) mae = dd;
  }
  return mae;
}

void paper_backtest_report(const double *equity, int n) {
  double mae = max_adverse_excursion(equity, n);
  /* emit mae stat for PDF summary */
}
