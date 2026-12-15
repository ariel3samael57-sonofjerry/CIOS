#include <stdint.h>
typedef int64_t fix_t;
static inline fix_t fix_mul(fix_t a, fix_t b) { return (a * b) >> 16; }
void fixed_matmul(const fix_t *A, const fix_t *B, fix_t *C, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            fix_t s = 0;
            for (int k = 0; k < n; k++) s += fix_mul(A[i*n+k], B[k*n+j]);
            C[i*n+j] = s;
        }
}
int fixed_unit_check(void) {
    fix_t I[4] = {1<<16,0,0,1<<16}, R[4];
    fixed_matmul(I, I, R, 2);
    return R[0]==(1<<16) && R[3]==(1<<16);
}
#include <stdint.h>
void skynet_fixed_matmul(int64_t *C, const int64_t *A, const int64_t *B, int n, int shift) {
  for (int i = 0; i < n; i++) {
    for (int j = 0; j < n; j++) {
      int64_t s = 0;
      for (int k = 0; k < n; k++) s += A[i*n+k] * B[k*n+j];
      C[i*n+j] = s >> shift;
    }
  }
}
#include <stdint.h>
void fixed_matmul(int64_t *C, const int64_t *A, const int64_t *B, int n, int shift) {
void fixed_matmul(const int32_t *a, const int32_t *b, int32_t *c, int n, int shift) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int64_t sum = 0;
            for (int k = 0; k < n; k++) {
                sum += (int64_t)a[i*n+k] * b[k*n+j];
            }
            c[i*n+j] = (int32_t)(sum >> shift);
        }
    }
}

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
