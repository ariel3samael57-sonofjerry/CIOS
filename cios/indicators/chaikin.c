/* paper-only; no mainnet, no keys */
double cios_chaikin_mf(const double *h, const double *l, const double *c,
/* paper-only Chaikin money flow, no mainnet */
double cmf_paper(const double *high, const double *low, const double *close,
                 const double *vol, int n) {
  if (n <= 0) return 0.0;
  double sum_mfv = 0.0, sum_vol = 0.0;
  for (int i = 0; i < n; i++) {
    double denom = high[i] - low[i];
    double mfm = (denom > 0.0)
      ? ((close[i] - low[i]) - (high[i] - close[i])) / denom
      : 0.0;
    sum_mfv += mfm * vol[i];
    sum_vol += vol[i];
  }
  return (sum_vol > 0.0) ? sum_mfv / sum_vol : 0.0;
}

                       const double *v, int n, int len) {
    if (len < n || n < 1) return 0.0;
    double num = 0.0, den = 0.0;
    for (int i = len - n; i < len; ++i) {
        double m = ((c[i] - l[i]) - (h[i] - c[i])) / (h[i] - l[i]);
        if (h[i] == l[i]) m = 0.0;
        num += m * v[i];
        den += v[i];
    }
    return den > 0.0 ? num / den : 0.0;
}
