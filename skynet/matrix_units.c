#include <stddef.h>

typedef struct { double v; } meter;
typedef struct { double v; } second;

static inline meter mul_ms(second s, double mps) {
    meter r = { s.v * mps };
    return r;
}

void matmul_units(const double *a, const double *b, double *c,
                  size_t n) {
    for (size_t i = 0; i < n; i++)
        for (size_t j = 0; j < n; j++) {
            double s = 0.0;
            for (size_t k = 0; k < n; k++)
                s += a[i*n+k] * b[k*n+j];
            c[i*n+j] = s;
        }
}
