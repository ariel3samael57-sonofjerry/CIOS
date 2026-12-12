/* paper only, no mainnet */
int ichimoku_regime(const double *hi, const double *lo, const double *cl, int n) {
  if (n < 52) return 0;
  double ten = (hi[n-9] + lo[n-9]) / 2;
  double kij = (hi[n-26] + lo[n-26]) / 2;
  double spanA = (ten + kij) / 2;
  double spanB = (hi[n-52] + lo[n-52]) / 2;
  if (cl[n-1] > spanA && cl[n-1] > spanB) return 1;
  if (cl[n-1] < spanA && cl[n-1] < spanB) return -1;
  return 0;
}
