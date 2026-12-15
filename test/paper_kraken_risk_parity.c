double risk_parity_alloc(double* vols, int n) {
  double sum = 0.0; for(int i=0;i<n;i++) sum += 1.0/vols[i];
  return 1.0 / sum;
}
