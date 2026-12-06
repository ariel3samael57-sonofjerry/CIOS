double calmar_custom(double ret, double* dd_hist, int n, int win) {
  if (win <= 0 || n < win) return 0.0;
  double maxdd = 0.0;
  for (int i = n - win; i < n; ++i) if (dd_hist[i] > maxdd) maxdd = dd_hist[i];
  return maxdd == 0.0 ? 0.0 : ret / maxdd;
}
