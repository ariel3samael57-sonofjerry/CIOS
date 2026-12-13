int ichimoku_walkforward_paper(const double *closes, int n) {
  if (n < 52) return 0;
  double tenkan = (closes[n-9] + closes[n-1]) / 2;
  double kijun = (closes[n-26] + closes[n-1]) / 2;
  double spanA = (tenkan + kijun) / 2;
  double spanB = (closes[n-52] + closes[n-1]) / 2;
  if (closes[n-1] > spanA && closes[n-1] > spanB) return 1;
  return 0;
}
