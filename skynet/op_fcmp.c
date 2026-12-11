#include <stdint.h>

static inline int32_t skynet_fcmp(double a, double b) {
    if (a < b) return -1;
    if (a > b) return 1;
    return 0;
}
