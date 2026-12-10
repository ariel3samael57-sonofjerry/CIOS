#include <stdint.h>

/* paper-only Kelly fraction simulator, fractional sizing */
static inline uint32_t kelly_frac(uint32_t p_win, uint32_t odds_b, uint32_t frac) {
    if (p_win == 0 || odds_b == 0 || frac == 0) return 0;
    uint32_t q = 10000 - p_win;
    int64_t num = (int64_t)p_win * odds_b - q;
    if (num <= 0) return 0;
    uint64_t f = ((uint64_t)num * frac) / (odds_b * 10000ULL);
    return (f > 10000) ? 10000 : (uint32_t)f;
}
