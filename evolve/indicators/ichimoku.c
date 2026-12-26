static void ichimoku_cloud(const double *hi, const double *lo, const double *cl, int n, double *ten, double *kij, double *spana, double *spanb) {
  for (int i = 0; i < n; i++) {
    ten[i] = (hi[i] + lo[i]) / 2.0;
    kij[i] = (hi[i+26] + lo[i+26]) / 2.0;
    spana[i] = (ten[i+26] + kij[i+26]) / 2.0;
    spanb[i] = (hi[i+52] + lo[i+52]) / 2.0;
  }
}
