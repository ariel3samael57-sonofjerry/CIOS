double paper_evolve_vwap(double *p, double *v, int n) {
  double pv = 0, tv = 0; int i;
  for (i = 0; i < n; i++) { pv += p[i] * v[i]; tv += v[i]; }
  return tv > 0 ? pv / tv : 0;
}
