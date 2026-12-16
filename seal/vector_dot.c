#include <stdint.h>

int64_t seal_vec_dot(const int64_t *a, const int64_t *b, uint32_t n, uint32_t *unit_out) {
    int64_t s = 0;
    for (uint32_t i = 0; i < n; i++) s += a[i] * b[i];
    if (unit_out) *unit_out = 1; /* dimensional product */
    return s;
}
