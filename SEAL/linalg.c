#include <stdint.h>
typedef struct { double v; uint64_t tag; } unit_t;
void matmul_unit(unit_t *C, const unit_t *A, const unit_t *B, int n) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            unit_t s = {0.0, A[i*n].tag | B[j].tag};
            for (int k = 0; k < n; k++)
                s.v += A[i*n+k].v * B[k*n+j].v;
            C[i*n+j] = s;
        }
}
