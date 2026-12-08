#include <stdbool.h>
bool matmul_unit(double *c, const double *a, const double *b, int n) {
  if (n <= 0) return false;
  for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++) {
      c[i*n + j] = 0.0;
      for (int k = 0; k < n; k++)
        c[i*n + j] += a[i*n + k] * b[k*n + j];
    }
  return true;
}
#include <stddef.h>

int matmul(double *C, const double *A, const double *B,
           size_t m, size_t n, size_t p) {
    if (m == 0 || n == 0 || p == 0) return -1;
    for (size_t i = 0; i < m; i++) {
        for (size_t j = 0; j < p; j++) {
            double s = 0.0;
            for (size_t k = 0; k < n; k++)
                s += A[i * n + k] * B[k * p + j];
            C[i * p + j] = s;
        }
    }
    return 0;
}
