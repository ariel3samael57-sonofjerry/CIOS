#include <stdint.h>

typedef enum {
    UNIT_LENGTH = 0,
    UNIT_MASS,
    UNIT_TIME,
    UNIT_INVALID
} unit_kind_t;

typedef struct {
    double value;
    unit_kind_t kind;
} dim_unit_t;

int dim_units_check(const dim_unit_t *a, const dim_unit_t *b) {
    if (!a || !b) return 0;
    if (a->kind == UNIT_INVALID || b->kind == UNIT_INVALID) return 0;
    return (a->kind == b->kind);
}

dim_unit_t dim_units_add(const dim_unit_t *a, const dim_unit_t *b) {
    dim_unit_t res = {0.0, UNIT_INVALID};
    if (!dim_units_check(a, b)) return res;
    res.value = a->value + b->value;
    res.kind = a->kind;
    return res;
}

dim_unit_t dim_units_sub(const dim_unit_t *a, const dim_unit_t *b) {
    dim_unit_t res = {0.0, UNIT_INVALID};
    if (!dim_units_check(a, b)) return res;
    res.value = a->value - b->value;
    res.kind = a->kind;
    return res;
}

dim_unit_t dim_units_mul(const dim_unit_t *a, const dim_unit_t *b) {
    dim_unit_t res = {0.0, UNIT_INVALID};
    if (!a || !b) return res;
    if (a->kind == UNIT_INVALID || b->kind == UNIT_INVALID) return res;
    res.value = a->value * b->value;
    res.kind = UNIT_INVALID; 
    return res;
}
