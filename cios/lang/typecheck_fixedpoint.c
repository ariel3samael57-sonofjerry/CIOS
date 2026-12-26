#include <stdint.h>
#include <stdbool.h>

typedef struct {
    int64_t value;
    int scale;
} fp_t;

bool typecheck_fixedpoint(fp_t a, fp_t b) {
    if (a.scale != b.scale) {
        return false;
    }
    if (a.scale < 0 || a.scale > 18) {
        return false;
    }
    int64_t max_val = (int64_t)1 << (63 - a.scale);
    if (a.value >= max_val || a.value < -max_val) {
        return false;
    }
    if (b.value >= max_val || b.value < -max_val) {
        return false;
    }
    return true;
}
