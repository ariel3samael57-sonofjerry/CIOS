#include <stdint.h>
void fp_matmul(int32_t *C, const int32_t *A, const int32_t *B, int n, int q) {
  for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
    int64_t s = 0; for (int k = 0; k < n; k++) s += (int64_t)A[i*n+k] * B[k*n+j];
    C[i*n+j] = (int32_t)((s >> q) + ((s >> (q-1)) & 1));
  }
}

typedef int64_t fixed_t;
#define FP_SCALE 16
void matmul_fixed(fixed_t *C, const fixed_t *A, const fixed_t *B, int n, uint32_t unit_tag) {
  for(int i=0; i<n; i++) for(int j=0; j<n; j++) {
    fixed_t s=0;
    for(int k=0; k<n; k++) s += (A[i*n+k] * B[k*n+j]) >> FP_SCALE;
    C[i*n+j] = s | (fixed_t)unit_tag;
  }
}
#include <stdint.h>
void fp_matmul(const int32_t *a, const int32_t *b, int32_t *c, int n, int shift) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int64_t s = 0;
            for (int k = 0; k < n; k++) s += (int64_t)a[i*n+k] * b[k*n+j];
            c[i*n+j] = (int32_t)(s >> shift);
        }
    }
}
