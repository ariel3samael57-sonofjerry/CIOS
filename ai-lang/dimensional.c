#include <stdint.h>
#include <stdbool.h>
#include <string.h>

typedef enum {
    DIM_NONE = 0,
    DIM_LENGTH = 1 << 0,
    DIM_MASS   = 1 << 1,
    DIM_TIME   = 1 << 2,
    DIM_CURRENT = 1 << 3,
    DIM_TEMP   = 1 << 4,
    DIM_AMOUNT = 1 << 5,
    DIM_LUMIN  = 1 << 6,
} dimension_base_t;

typedef struct {
    int8_t exp[7];
} dimension_t;

static inline dimension_t dim_zero(void) {
    dimension_t d = {0};
    return d;
}

static inline dimension_t dim_base(dimension_base_t base, int8_t exp) {
    dimension_t d = {0};
    int idx = __builtin_ctz(base);
    if (idx < 7) d.exp[idx] = exp;
    return d;
}

static inline dimension_t dim_mul(dimension_t a, dimension_t b) {
    for (int i = 0; i < 7; i++) a.exp[i] += b.exp[i];
    return a;
}

static inline dimension_t dim_div(dimension_t a, dimension_t b) {
    for (int i = 0; i < 7; i++) a.exp[i] -= b.exp[i];
    return a;
}

static inline dimension_t dim_pow(dimension_t a, int8_t n) {
    for (int i = 0; i < 7; i++) a.exp[i] *= n;
    return a;
}

static inline bool dim_eq(dimension_t a, dimension_t b) {
    return memcmp(a.exp, b.exp, sizeof(a.exp)) == 0;
}

static inline bool dim_compatible(dimension_t a, dimension_t b) {
    return dim_eq(a, b);
}

bool dim_check_add(dimension_t a, dimension_t b) {
    return dim_compatible(a, b);
}

bool dim_check_mul(dimension_t a, dimension_t b, dimension_t *out) {
    *out = dim_mul(a, b);
    return true;
}

bool dim_check_div(dimension_t a, dimension_t b, dimension_t *out) {
    *out = dim_div(a, b);
    return true;
}

bool dim_check_pow(dimension_t a, int8_t n, dimension_t *out) {
    *out = dim_pow(a, n);
    return true;
}

bool dim_check_assign(dimension_t expected, dimension_t actual) {
    return dim_compatible(expected, actual);
}

const char *dim_to_string(dimension_t d, char *buf, size_t len) {
    static const char *names[7] = {"L", "M", "T", "I", "Θ", "N", "J"};
    size_t pos = 0;
    bool first = true;
    for (int i = 0; i < 7 && pos < len - 1; i++) {
        if (d.exp[i] != 0) {
            if (!first) buf[pos++] = '·';
            pos += snprintf(buf + pos, len - pos, "%s", names[i]);
            if (d.exp[i] != 1) pos += snprintf(buf + pos, len - pos, "^%d", d.exp[i]);
            first = false;
        }
    }
    if (first) buf[pos++] = '1';
    buf[pos] = '\0';
    return buf;
}
