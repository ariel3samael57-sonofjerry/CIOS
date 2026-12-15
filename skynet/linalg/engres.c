double engres_solve(double g[4][4], double v[4]) {
  for (int i=0; i<3; i++) {
    double piv = g[i][i];
    for (int j=i; j<4; j++) g[i][j] /= piv;
    v[i] /= piv;
    for (int k=i+1; k<4; k++) {
      double f = g[k][i];
      for (int j=i; j<4; j++) g[k][j] -= f * g[i][j];
      v[k] -= f * v[i];
    }
  }
  return v[3];
}
void matrix_multiply(const double *a, const double *b, double *c, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            double s = 0.0;
            for (int k = 0; k < n; k++) s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s;
        }
}
void mat3_mul(float *C, const float *A, const float *B) {
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++) {
            C[i*3 + j] = 0.0f;
            for (int k = 0; k < 3; k++)
                C[i*3 + j] += A[i*3 + k] * B[k*3 + j];
        }
}
