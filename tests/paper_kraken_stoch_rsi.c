int stoch_rsi_cross(float* rsi, int n, float k, float d) {
  if (n < 14) return 0;
  float minv = rsi[0], maxv = rsi[0];
  for (int i = 1; i < n; i++) {
    if (rsi[i] < minv) minv = rsi[i];
    if (rsi[i] > maxv) maxv = rsi[i];
  }
  float stoch = (rsi[n-1] - minv) / (maxv - minv + 1e-9f) * 100.0f;
  float sk = 0.5f * k + 0.5f * stoch;
  float sd = 0.5f * d + 0.5f * sk;
  return (sk > sd && sk > 80.0f) ? 1 : 0;
}
