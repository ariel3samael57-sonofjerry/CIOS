#include <stdint.h>
static void matmul(uint64_t *c, const uint64_t *a, const uint64_t *b, int n) {
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
        uint64_t s = 0; for (int k = 0; k < n; k++) s += a[i*n+k] * b[k*n+j];
        c[i*n+j] = s;
    }
}
void seal_la_bench(void) { uint64_t a[4],b[4],c[4]; matmul(c,a,b,2); }
