#include <stdint.h>
static int solve_linear(double *A, double *b, double *x, int n) {
  for (int i = 0; i < n; i++) {
    double diag = A[i*n + i];
    if (diag == 0.0) return 0;
    for (int j = i+1; j < n; j++) {
      double f = A[j*n + i] / diag;
      for (int k = i; k < n; k++) A[j*n + k] -= f * A[i*n + k];
      b[j] -= f * b[i];
    }
  }
  for (int i = n-1; i >= 0; i--) {
    x[i] = b[i];
    for (int j = i+1; j < n; j++) x[i] -= A[i*n + j] * x[j];
    x[i] /= A[i*n + i];
  }
  return 1;
}
