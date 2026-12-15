#include <stdint.h>

static int32_t cci_backtest(const int32_t *tp, const int32_t *sma, const int32_t *md, size_t n) {
    int32_t wins = 0;
    for (size_t i = 0; i < n; i++) {
        int32_t cci = (tp[i] - sma[i]) / (md[i] / 100);
        if (cci > 100 && i > 0 && tp[i] > tp[i-1]) wins++;
        if (cci < -100 && i > 0 && tp[i] < tp[i-1]) wins++;
    }
    return wins;
}
