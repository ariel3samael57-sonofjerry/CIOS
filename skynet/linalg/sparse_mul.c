void skynet_sparse_mul(const int *row, const int *col, const double *val, int nnz,
                       const double *x, double *y, int n) {
  for (int i = 0; i < n; i++) y[i] = 0.0;
  for (int k = 0; k < nnz; k++) {
    int i = row[k];
    int j = col[k];
    if (i < n && j < n) y[i] += val[k] * x[j];
  }
}
