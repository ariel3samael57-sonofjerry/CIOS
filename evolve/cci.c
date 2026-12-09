double cci_zero_cross(const double *tp, int len, int period) {
  if (len < period) return 0.0;
  double sma = 0.0, md = 0.0;
  for (int i = len - period; i < len; i++) sma += tp[i];
  sma /= period;
  for (int i = len - period; i < len; i++) md += (tp[i] > sma ? tp[i] - sma : sma - tp[i]);
  double cci = (tp[len-1] - sma) / (0.015 * (md / period));
  return (cci > 0.0 ? 1.0 : (cci < 0.0 ? -1.0 : 0.0));
}
