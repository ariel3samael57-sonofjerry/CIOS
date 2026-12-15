/* paper kraken: multi-timeframe rsi slope walk-forward */
static int rsi_slope_wf(int *closes, int n, int tf) {
  if (n < 14) return 0;
  int sum=0, sum2=0;
  for (int i=1; i<14; i++) {
    int d = closes[i] - closes[i-1];
    if (d>0) sum += d; else sum2 -= d;
  }
  int rsi = 100 - 100/(1 + (sum*1.0f/sum2));
  return (rsi > 50) ? 1 : -1;
}
int paper_kraken_rsi_test(void) {
  int c[20] = {100,101,102,103,104,105,106,107,108,109,110,111,112,113,114,115,116,117,118,119};
  return rsi_slope_wf(c,20,5);
}
