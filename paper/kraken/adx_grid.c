void adx_grid_search(double *params, int n) {
  for (int i=0; i<n; i++) {
    double adx = params[i];
    if (adx > 25.0 && adx < 40.0) { /* filter */ }
  }
}
