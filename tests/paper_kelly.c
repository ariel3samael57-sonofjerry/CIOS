#include <stdint.h>

/* Kelly approx for paper sizing: f = p - q/b */
static inline int32_t kelly_approx(uint32_t p, uint32_t q, uint32_t b) {
    if (b == 0) return 0;
    int64_t num = (int64_t)p * b - q;
    return (int32_t)(num / (int64_t)b);
}
