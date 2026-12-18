#include <math.h>

typedef enum {
    SEAL_OK = 0,
    SEAL_ERR_NULL = 1,
    SEAL_ERR_UNIT_MISMATCH = 2
} seal_status_t;

typedef enum {
    SEAL_UNIT_NONE = 0,
    SEAL_UNIT_KG = 1,
    SEAL_UNIT_M = 2,
    SEAL_UNIT_S = 3
} seal_unit_t;

typedef struct {
    double value;
    seal_unit_t unit;
} seal_scalar_t;

seal_status_t seal_scalar_mul(seal_scalar_t *result, const seal_scalar_t *a, const seal_scalar_t *b) {
    if (!result || !a || !b) return SEAL_ERR_NULL;
    if (a->unit != b->unit) return SEAL_ERR_UNIT_MISMATCH;

    result->value = a->value * b->value;
    result->unit = a->unit;
    return SEAL_OK;
}

seal_status_t seal_scalar_mul_unit(seal_scalar_t *result, const seal_scalar_t *a, const seal_unit_t unit) {
    if (!result || !a) return SEAL_ERR_NULL;
    if (a->unit != unit) return SEAL_ERR_UNIT_MISMATCH;

    result->value = a->value;
    result->unit = unit;
    return SEAL_OK;
}

seal_status_t seal_scalar_mul_add(seal_scalar_t *result, const seal_scalar_t *a, const seal_scalar_t *b) {
    if (!result || !a || !b) return SEAL_ERR_NULL;
    if (a->unit != b->unit) return SEAL_ERR_UNIT_MISMATCH;
    result->value = a->value + b->value;
    result->unit = a->unit;
    return SEAL_OK;
}
