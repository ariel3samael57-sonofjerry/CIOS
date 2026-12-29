#include <stdint.h>
#include <stdbool.h>

typedef enum {
    UNIT_NONE = 0,
    UNIT_METER,
    UNIT_SECOND,
    UNIT_KILOGRAM
} UnitKind;

typedef struct {
    UnitKind kind;
    int32_t exponent;
} UnitDim;

typedef struct {
    UnitDim dims[3];
    int32_t count;
} UnitAnnotation;

static bool unit_eq(const UnitAnnotation *a, const UnitAnnotation *b) {
    if (a->count != b->count) return false;
    for (int i = 0; i < a->count; i++) {
        if (a->dims[i].kind != b->dims[i].kind) return false;
        if (a->dims[i].exponent != b->dims[i].exponent) return false;
    }
    return true;
}

static bool unit_add(const UnitAnnotation *a, const UnitAnnotation *b, UnitAnnotation *out) {
    out->count = 0;
    for (int i = 0; i < a->count; i++) {
        bool found = false;
        for (int j = 0; j < b->count; j++) {
            if (a->dims[i].kind == b->dims[j].kind) {
                out->dims[out->count].kind = a->dims[i].kind;
                out->dims[out->count].exponent = a->dims[i].exponent + b->dims[j].exponent;
                out->count++;
                found = true;
                break;
            }
        }
        if (!found) {
            out->dims[out->count] = a->dims[i];
            out->count++;
        }
    }
    return true;
}
