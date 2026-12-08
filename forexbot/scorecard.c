#include <stdint.h>

typedef struct {
    int64_t pnl;
    uint32_t trades;
} scorecard_t;

scorecard_t forex_benchmark_scorecard(const int64_t *ref_pnl, uint32_t n) {
    scorecard_t s = {0};
    for (uint32_t i = 0; i < n; i++) s.pnl += ref_pnl[i];
    s.trades = n;
    return s;
}
