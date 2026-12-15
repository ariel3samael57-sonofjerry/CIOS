#include <stdint.h>

/* paper-only Kelly variant for risk tests */
static int64_t kelly_size(int64_t bankroll, int64_t win_prob_q16, int64_t odds_q16) {
    int64_t p = win_prob_q16;
    int64_t q = (1<<16) - p;
    int64_t b = odds_q16;
    int64_t num = (p * b) - (q << 16);
    if (num <= 0) return 0;
    int64_t f = num / b;
    if (f > (1<<16)) f = (1<<16);
    return (bankroll * f) >> 16;
}
