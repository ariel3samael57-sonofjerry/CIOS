#include <stdint.h>
void skynet_fixed_matmul(int64_t *c, const int64_t *a, const int64_t *b, int n, int shift) {
  for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
    int64_t s = 0; for (int k = 0; k < n; k++) s += a[i*n+k] * b[k*n+j];
    c[i*n+j] = s >> shift;
  }
}
#include <stdint.h>
void skynet_fixed_matmul(int64_t *restrict c, const int64_t *restrict a, const int64_t *restrict b, int n, int shift) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int64_t s = 0;
            for (int k = 0; k < n; k++) s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s >> shift;
        }
    }
}
