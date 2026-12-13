#include <stdint.h>
void fixed_matmul(int64_t *C, const int64_t *A, const int64_t *B, int n, int shift) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int64_t s = 0;
            for (int k = 0; k < n; k++) s += A[i*n+k] * B[k*n+j];
            C[i*n+j] = s >> shift;
        }
    }
}
void fixed_matmul(int32_t *C, const int32_t *A, const int32_t *B, int n, int shift) {
  for (int i = 0; i < n; i++)
    for (int j = 0; j < n; j++) {
      int64_t s = 0;
      for (int k = 0; k < n; k++) s += (int64_t)A[i*n+k] * B[k*n+j];
      C[i*n+j] = s >> shift;
    }
}
