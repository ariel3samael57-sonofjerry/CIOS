#include <stdint.h>
#include <math.h>

typedef struct {
    double highest;
    double lowest;
    double stop;
    int active;
} AtrTrailingStop;

void atr_ts_init(AtrTrailingStop *ts, double open, double atr, int long_pos) {
    ts->active = 1;
    if (long_pos) {
        ts->highest = open;
        ts->lowest = 0.0;
        ts->stop = open - atr;
    } else {
        ts->lowest = open;
        ts->highest = 0.0;
        ts->stop = open + atr;
    }
}

int atr_ts_update(AtrTrailingStop *ts, double price, double atr, int long_pos) {
    if (!ts->active) return 0;

    if (long_pos) {
        if (price > ts->highest) {
            ts->highest = price;
            ts->stop = price - atr;
        }
        if (price < ts->stop) {
            ts->active = 0;
            return 1;
        }
    } else {
        if (price < ts->lowest) {
            ts->lowest = price;
            ts->stop = price + atr;
        }
        if (price > ts->stop) {
            ts->active = 0;
            return 1;
        }
    }
    return 0;
}
