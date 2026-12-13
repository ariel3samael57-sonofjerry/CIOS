#include <stdint.h>
static int64_t obv = 0;
static int64_t prev_close = 0;

int obv_trend_filter(int64_t close, int64_t volume) {
    if (prev_close == 0) {
        prev_close = close;
        return 0;
    }
    if (close > prev_close) obv += volume;
    else if (close < prev_close) obv -= volume;
    prev_close = close;
    return (obv > 0) ? 1 : (obv < 0) ? -1 : 0;
}
