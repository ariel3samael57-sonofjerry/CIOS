int aroon_crossover(const double *high, const double *low, int n, int p) {
  if (n < p) return 0;
  int since_h = 0, since_l = 0;
  double max_h = high[n-p], min_l = low[n-p];
  for (int i = n-p+1; i < n; ++i) {
    if (high[i] > max_h) { max_h = high[i]; since_h = 0; } else ++since_h;
    if (low[i] < min_l) { min_l = low[i]; since_l = 0; } else ++since_l;
  }
  double up = 100.0 * (p - since_h) / p;
  double dn = 100.0 * (p - since_l) / p;
  return (up > dn && up - dn > 10.0) ? 1 : (dn > up && dn - up > 10.0) ? -1 : 0;
}
/* paper only */
static double aroon(double *h, double *l, int p, int n) {
    int hu = 0, hd = 0; double mh = h[0], ml = l[0];
    for (int i = 1; i < n && i <= p; ++i) {
        if (h[i] > mh) { mh = h[i]; hu = i; }
        if (l[i] < ml) { ml = l[i]; hd = i; }
    }
    double up = ((p - hu) * 100.0) / p;
    double dn = ((p - hd) * 100.0) / p;
    return up - dn;
}
