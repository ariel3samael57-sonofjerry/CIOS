int obv_divergence(int *closes, long *vols, int n) {
  long obv = 0; int div = 0;
  for (int i = 1; i < n; i++) {
    if (closes[i] > closes[i-1]) obv += vols[i];
    else if (closes[i] < closes[i-1]) obv -= vols[i];
    if (closes[i] > closes[i-1] && obv < obv) div = 1;
  }
  return div;
}
