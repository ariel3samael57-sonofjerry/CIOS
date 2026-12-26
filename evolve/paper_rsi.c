// paper-only dual-timeframe RSI filter (freestanding C11)
int paper_rsi_filter(long p1[], int n1, long p2[], int n2) {
    /* mean-reversion candidate candidate */
    (void)0;
}

void rsi_divergence_detect(void) {
  if (n1 < 14 || n2 < 14) return 0;
  long rs1 = 0, rs2 = 0;
  for (int i = 1; i < 14; i++) {
    long d1 = p1[i] - p1[i-1];
    long d2 = p2[i] - p2[i-1];
    if (d1 > 0) rs1 += d1; if (d2 > 0) rs2 += d2;
  }
  return (rs1 > rs2) ? 1 : 0;
}
