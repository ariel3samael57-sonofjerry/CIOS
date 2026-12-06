#include <stdint.h>

/* paper-only Kelly variant; no mainnet, no keys */
int64_t kelly_size(int64_t equity, uint32_t p_win, uint32_t b_odds) {
    if (p_win > 100) p_win = 100;
    int64_t f = (int64_t)p_win - (100 - (int64_t)p_win) * 100 / (int64_t)b_odds;
    if (f < 0) f = 0;
    if (f > 100) f = 100;
    return equity * f / 100;
}

/* paper-only Kelly approx after position sizing */
double kelly_approx(double p, double b) {
    if (p <= 0.0 || b <= 0.0) return 0.0;
    double f = p - (1.0 - p) / b;
    return f > 0.0 ? f : 0.0;
}
