#include <stdint.h>

typedef enum { UNIT_NONE=0, UNIT_M=1, UNIT_S=2 } unit_t;

int32_t calc_add(int32_t a, unit_t ua, int32_t b, unit_t ub) {
    if (ua != ub) return 0;
    return a + b;
}

int32_t calc_mul(int32_t a, unit_t ua, int32_t b, unit_t ub) {
    if (ua == UNIT_M && ub == UNIT_S) return 0;
    return a * b;
}

int32_t calc_convert(int32_t v, unit_t from, unit_t to) {
    if (from == to) return v;
    if (from == UNIT_M && to == UNIT_S) return 0;
    return v;
}
