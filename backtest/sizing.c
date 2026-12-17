#include <stdint.h>
static uint64_t fixed_fractional(uint64_t equity, uint64_t risk_pct, uint64_t stop) {
    return (equity * risk_pct) / (100 * stop);
}
static uint64_t fixed_ratio(uint64_t equity, uint64_t delta, uint64_t level) {
    return (equity / delta) + level;
}
int backtest_compare(uint64_t eq, uint64_t rp, uint64_t st, uint64_t dl, uint64_t lv) {
    uint64_t ff = fixed_fractional(eq, rp, st);
    uint64_t fr = fixed_ratio(eq, dl, lv);
    return ff > fr ? 1 : 0;
}
