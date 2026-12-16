static double stoch_k(double c, double l14, double h14) {
  if (h14 == l14) return 50.0;
  return 100.0 * (c - l14) / (h14 - l14);
}

int paper_stoch_crossover(double closes[14], double lows[14], double highs[14]) {
  double k = stoch_k(closes[13], lows[0], highs[0]);
  double k_prev = stoch_k(closes[12], lows[0], highs[0]);
  double d = (k + k_prev) / 2.0;
  if (k > d && k_prev <= d) return 1;
  if (k < d && k_prev >= d) return -1;
  return 0;
}
