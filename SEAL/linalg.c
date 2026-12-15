#include <stdint.h>
typedef struct { double v; uint64_t tag; } unit_t;
void seal_matmul(const double *a, const double *b, double *c,
                 size_t m, size_t n, size_t p) {
  for (size_t i = 0; i < m; ++i)
    for (size_t j = 0; j < p; ++j) {
      double s = 0.0;
      for (size_t k = 0; k < n; ++k)
        s += a[i*n + k] * b[k*p + j];
      c[i*p + j] = s;
    }
}

void matmul_unit(unit_t *C, const unit_t *A, const unit_t *B, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            unit_t s = {0.0, A[i*n].tag | B[j].tag};
            for (int k = 0; k < n; k++)
                s.v += A[i*n+k].v * B[k*n+j].v;
            C[i*n+j] = s;
        }
}
