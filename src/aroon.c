double cios_aroon(double *high, double *low, int len, int period) {
  if (len < period || period <= 0) return 0.0;
  int since_h = 0, since_l = 0;
  double mh = high[len - period];
  double ml = low[len - period];
  for (int i = len - period + 1; i < len; ++i) {
    if (high[i] >= mh) { mh = high[i]; since_h = len - 1 - i; }
    if (low[i] <= ml) { ml = low[i]; since_l = len - 1 - i; }
  }
  double up = ((period - since_h) * 100.0) / period;
  double dn = ((period - since_l) * 100.0) / period;
  return up - dn;
}
