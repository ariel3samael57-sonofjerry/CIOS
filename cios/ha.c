#include <stdint.h>

typedef struct {
    double open;
    double high;
    double low;
    double close;
} OHLC;

typedef struct {
    double open;
    double high;
    double low;
    double close;
} HA;

HA ha_compute(const OHLC *candles, const HA *prev, size_t i) {
    HA ha;
    double prev_close = (i > 0) ? prev[i-1].close : candles[0].open;
    
    ha.close = (candles[i].open + candles[i].high + candles[i].low + candles[i].close) / 4.0;
    ha.open = (prev_close + (i > 0 ? prev[i-1].close : candles[0].open)) / 2.0;
    ha.high = (candles[i].high > ha.close) ? candles[i].high : ha.close;
    if (ha.high < ha.open) ha.high = ha.open;
    
    ha.low = (candles[i].low < ha.close) ? candles[i].low : ha.close;
    if (ha.low > ha.open) ha.low = ha.open;
    
    return ha;
}

void ha_generate(const OHLC *candles, HA *out, size_t n) {
    for (size_t i = 0; i < n; i++) {
        out[i] = ha_compute(candles, out, i);
    }
}
