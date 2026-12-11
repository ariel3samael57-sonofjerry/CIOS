int cios_rsi_divergence(float *closes, int n, float *rsi) {
  if (n < 15) return 0;
  float avg_gain = 0, avg_loss = 0;
  for (int i = 1; i < 15; i++) {
    float d = closes[i] - closes[i-1];
    if (d > 0) avg_gain += d; else avg_loss -= d;
  }
  avg_gain /= 14; avg_loss /= 14;
  float rs = avg_loss ? avg_gain / avg_loss : 0;
  *rsi = 100 - (100 / (1 + rs));
  for (int i = 15; i < n; i++) {
    float d = closes[i] - closes[i-1];
    avg_gain = (avg_gain * 13 + (d > 0 ? d : 0)) / 14;
    avg_loss = (avg_loss * 13 + (d < 0 ? -d : 0)) / 14;
    rs = avg_loss ? avg_gain / avg_loss : 0;
    *rsi = 100 - (100 / (1 + rs));
  }
  return (*rsi > 70 || *rsi < 30) ? 1 : 0;
}
