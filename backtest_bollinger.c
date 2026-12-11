int backtest_bollinger_squeeze(const double *closes, int n, double mult) {
  if (n < 20) return 0;
  double sum = 0, sq = 0;
  for (int i = n-20; i < n; i++) { sum += closes[i]; sq += closes[i]*closes[i]; }
  double ma = sum/20, sd = __builtin_sqrt(sq/20 - ma*ma);
  double upper = ma + mult*sd, lower = ma - mult*sd;
  return (closes[n-1] > upper || closes[n-1] < lower) ? 1 : 0;
}
