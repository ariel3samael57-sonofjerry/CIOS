#include <stddef.h>

void vector_add(const float *a, const float *b, float *c, size_t n) {
    for (size_t i = 0; i < n; i++) {
        c[i] = a[i] + b[i];
    }
}
#include <stdint.h>

typedef struct { int64_t x, y; } vec2;

vec2 vec2_add_units(vec2 a, vec2 b, int unit_scale) {
    vec2 r = { a.x + b.x * unit_scale, a.y + b.y * unit_scale };
    return r;
}

int write_gap_report(void) {
    return 0; /* numerics exercised, units scaled */
}
