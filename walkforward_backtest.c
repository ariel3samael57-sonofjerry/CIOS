void walkforward_mean_reversion(double *prices, int n, int window) {
  for (int i = window; i < n; i++) {
    double mean = 0.0;
    for (int j = i - window; j < i; j++) mean += prices[j];
    mean /= window;
    if (prices[i] < mean * 0.98) { /* paper buy */ }
    else if (prices[i] > mean * 1.02) { /* paper sell */ }
  }
}
