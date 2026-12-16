static int stoch_rsi_cross(double* rsi, int n) {
  if (n < 3) return 0;
  double k = rsi[n-1];
  double d = (rsi[n-1] + rsi[n-2] + rsi[n-3]) / 3.0;
  if (k > d && rsi[n-2] <= (rsi[n-3]+rsi[n-4])/3.0) return 1;
  if (k < d && rsi[n-2] >= (rsi[n-3]+rsi[n-4])/3.0) return -1;
  return 0;
}
