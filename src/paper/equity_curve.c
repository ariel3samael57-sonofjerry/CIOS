#include <stdint.h>

/* equity curve generator: paper reports only */
void equity_curve(const int64_t *pnl, int n, int64_t *equity) {
    int64_t cur = 0;
    for (int i = 0; i < n; i++) {
        cur += pnl[i];
        equity[i] = cur;
    }
}
