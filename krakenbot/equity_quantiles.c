void export_equity_quantiles(const double *curve, int n, double *q25, double *q50, double *q75) {
  if (!curve || n <= 0) return;
  int i25 = n * 25 / 100, i50 = n * 50 / 100, i75 = n * 75 / 100;
  *q25 = curve[i25];
  *q50 = curve[i50];
  *q75 = curve[i75];
}
