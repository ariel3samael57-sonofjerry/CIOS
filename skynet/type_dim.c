#include <stdint.h>
#include <stdbool.h>

typedef enum {
    DIM_NONE = 0,
    DIM_LENGTH,
    DIM_MASS,
    DIM_TIME,
    DIM_CURRENT,
    DIM_TEMP,
    DIM_AMOUNT,
    DIM_LUMINOUS
} DimKind;

typedef struct {
    int8_t exp[8];
} DimVector;

static void dim_init(DimVector *v) {
    for (int i = 0; i < 8; i++) v->exp[i] = 0;
}

static void dim_set(DimVector *v, DimKind k, int8_t e) {
    v->exp[k] = e;
}

static bool dim_eq(const DimVector *a, const DimVector *b) {
    for (int i = 0; i < 8; i++) {
        if (a->exp[i] != b->exp[i]) return false;
    }
    return true;
}

static void dim_mul(DimVector *out, const DimVector *a, const DimVector *b) {
    for (int i = 0; i < 8; i++) out->exp[i] = a->exp[i] + b->exp[i];
}

static void dim_div(DimVector *out, const DimVector *a, const DimVector *b) {
    for (int i = 0; i < 8; i++) out->exp[i] = a->exp[i] - b->exp[i];
}

bool dim_check_compatible(const DimVector *lhs, const DimVector *rhs) {
    return dim_eq(lhs, rhs);
}

bool dim_check_division(const DimVector *lhs, const DimVector *rhs, DimVector *result) {
    dim_div(result, lhs, rhs);
    return true;
}
