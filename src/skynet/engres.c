#include <stdint.h>
#include <stddef.h>

/* Fixed-point: 16.16 format */
#define ENGRES_SHIFT 16
#define ENGRES_ONE (1 << ENGRES_SHIFT)

typedef struct {
    int32_t val;
} engres_fp_t;

engres_fp_t engres_from_int(int32_t i) {
    return (engres_fp_t){ i << ENGRES_SHIFT };
}

int32_t engres_to_int(engres_fp_t f) {
    return f.val >> ENGRES_SHIFT;
}

engres_fp_t engres_add(engres_fp_t a, engres_fp_t b) {
    return (engres_fp_t){ a.val + b.val };
}

engres_fp_t engres_sub(engres_fp_t a, engres_fp_t b) {
    return (engres_fp_t){ a.val - b.val };
}

engres_fp_t engres_mul(engres_fp_t a, engres_fp_t b) {
    int64_t prod = (int64_t)a.val * b.val;
    return (engres_fp_t){ (int32_t)(prod >> ENGRES_SHIFT) };
}

engres_fp_t engres_div(engres_fp_t a, engres_fp_t b) {
    if (b.val == 0) return (engres_fp_t){ 0 };
    int64_t num = (int64_t)a.val << ENGRES_SHIFT;
    return (engres_fp_t){ (int32_t)(num / b.val) };
}

int engres_eq(engres_fp_t a, engres_fp_t b) {
    return a.val == b.val;
}

int engres_lt(engres_fp_t a, engres_fp_t b) {
    return a.val < b.val;
}
#include <stdint.h>

uint64_t engres_read_sensor(void) {
    return 0;
}
