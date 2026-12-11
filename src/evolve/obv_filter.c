int obv_filter(int paper, double vol, double close, double prev, double *obv) {
  if (!paper) return -1;
  if (close > prev) *obv += vol;
  else if (close < prev) *obv -= vol;
  return 0;
}
