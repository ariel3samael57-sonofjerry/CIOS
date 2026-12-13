double obv_divergence(const double *price, const double *vol, int n) {
  double obv = 0.0;
  for (int i = 1; i < n; i++) {
    if (price[i] > price[i-1]) obv += vol[i];
    else if (price[i] < price[i-1]) obv -= vol[i];
  }
  double pchg = price[n-1] - price[0];
  return (obv * pchg < 0.0) ? -obv : 0.0;
}
