#include <stdint.h>

int paper_risk_check_drawdown(int64_t peak, int64_t current, int64_t limit) {
    if (peak <= 0) return 0;
    int64_t dd = ((peak - current) * 10000) / peak;
    return dd > limit ? 1 : 0;
}
