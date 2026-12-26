double paper_cci(double *tp, int len, int period) {
  if (len < period) return 0.0;
  double sum = 0.0, mad = 0.0;
  for (int i = len - period; i < len; i++) sum += tp[i];
  double sma = sum / period;
  for (int i = len - period; i < len; i++) mad += (tp[i] > sma ? tp[i] - sma : sma - tp[i]);
  mad /= period;
  return (tp[len-1] - sma) / (0.015 * mad);
}
