#include <stddef.h>
void vecmat_mul(const float *v, const float *m, float *r, size_t n, int *gap) {
    *gap = 0;
    for (size_t i = 0; i < n; ++i) {
        float s = 0.0f;
        for (size_t j = 0; j < n; ++j) {
            if (m[i*n+j] == 0.0f) ++*gap;
            s += v[j] * m[i*n+j];
        }
        r[i] = s;
    }
}
