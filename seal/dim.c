#include <stdint.h>

typedef struct {
    double v;
    int8_t d[7];
} dim_t;

dim_t dim_add(dim_t a, dim_t b) {
    dim_t r = {a.v + b.v, {0}};
    for (int i = 0; i < 7; i++) r.d[i] = a.d[i];
    return r;
}

dim_t dim_mul(dim_t a, dim_t b) {
    dim_t r = {a.v * b.v, {0}};
    for (int i = 0; i < 7; i++) r.d[i] = a.d[i] + b.d[i];
    return r;
}
