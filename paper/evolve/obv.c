#include <stdint.h>

typedef struct {
    int64_t obv;
    int8_t div_signal;
} obv_state;

static obv_state obv_update(int64_t close, int64_t prev_close, uint64_t vol, int64_t prev_obv) {
    obv_state s;
    s.obv = prev_obv;
    if (close > prev_close) s.obv += (int64_t)vol;
    else if (close < prev_close) s.obv -= (int64_t)vol;
    s.div_signal = 0;
    if (close > prev_close && s.obv < prev_obv) s.div_signal = -1;
    else if (close < prev_close && s.obv > prev_obv) s.div_signal = 1;
    return s;
}
