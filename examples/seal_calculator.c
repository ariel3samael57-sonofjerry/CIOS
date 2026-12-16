#include <stdint.h>

typedef struct { int64_t v; uint32_t unit; } val_t;

static int64_t dot(val_t *a, val_t *b, int n) {
    int64_t s = 0;
    for (int i = 0; i < n; i++) {
        if (a[i].unit != b[i].unit) return 0;
        s += a[i].v * b[i].v;
    }
    return s;
}

int seal_calc_example(void) {
    val_t x[2] = {{2,1},{3,1}};
    val_t y[2] = {{4,1},{5,1}};
    return dot(x, y, 2) == 23;
}
