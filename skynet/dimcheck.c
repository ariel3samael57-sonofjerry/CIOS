#include <stdint.h>

typedef struct {
    int8_t mass;
    int8_t length;
    int8_t time;
} dim_t;

int dim_eq(dim_t a, dim_t b) {
    return a.mass == b.mass && a.length == b.length && a.time == b.time;
}

int dim_mul(dim_t a, dim_t b, dim_t *r) {
    r->mass = a.mass + b.mass;
    r->length = a.length + b.length;
    r->time = a.time + b.time;
    return 0;
}
