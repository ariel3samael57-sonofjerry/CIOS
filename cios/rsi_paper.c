int cios_rsi_div_paper(const float *p, int n, float *rsi_out) {
  if (n < 15) return 0;
  float ag = 0, al = 0;
  for (int i = 1; i < 15; i++) {
    float d = p[i] - p[i-1];
    if (d > 0) ag += d; else al -= d;
  }
  float rs = ag / (al > 0 ? al : 1);
  *rsi_out = 100 - 100 / (1 + rs);
  return (*rsi_out > 70 || *rsi_out < 30) ? 1 : 0;
}
