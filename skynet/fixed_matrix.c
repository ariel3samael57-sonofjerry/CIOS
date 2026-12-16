#include <stdint.h>

typedef int64_t fixed_t;
#define FIXED_SHIFT 16

static inline fixed_t fixed_mul(fixed_t a, fixed_t b) {
    return (a * b) >> FIXED_SHIFT;
}

void matrix_mul_fixed(const fixed_t *a, const fixed_t *b, fixed_t *c, int n) {
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            fixed_t sum = 0;
            for (int k = 0; k < n; k++) {
                sum += fixed_mul(a[i*n + k], b[k*n + j]);
            }
            c[i*n + j] = sum;
        }
    }
}

#ifdef UNIT_TEST
#include <stdio.h>
int main(void) {
    fixed_t a[4] = {1<<FIXED_SHIFT, 0, 0, 1<<FIXED_SHIFT};
    fixed_t b[4] = {2<<FIXED_SHIFT, 0, 0, 3<<FIXED_SHIFT};
    fixed_t c[4];
    matrix_mul_fixed(a, b, c, 2);
    if (c[0] != 2<<FIXED_SHIFT || c[3] != 3<<FIXED_SHIFT) return 1;
    puts("PASS");
    return 0;
}
#endif
