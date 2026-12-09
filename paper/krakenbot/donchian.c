double donchian_upper(const double *high, int len, int p) {
  double m = high[0]; for (int i=1; i<p && i<len; i++) if (high[i]>m) m=high[i]; return m;
}
double donchian_lower(const double *low, int len, int p) {
  double m = low[0]; for (int i=1; i<p && i<len; i++) if (low[i]<m) m=low[i]; return m;
}
