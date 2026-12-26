#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double adx;
    double threshold;
} TrendFilter;

TrendFilter trend_filter_init(double threshold) {
    TrendFilter f;
    f.adx = 0.0;
    f.threshold = threshold;
    return f;
}

void trend_filter_update(TrendFilter *f, double plus_di, double minus_di, double tr) {
    if (tr <= 0.0) {
        f->adx = 0.0;
        return;
    }

    double dx = (plus_di - minus_di) / (plus_di + minus_di);
    if (dx < 0.0) dx = -dx;

    if (f->adx == 0.0) {
        f->adx = dx;
    } else {
        f->adx = (f->adx + dx) / 2.0;
    }
}

bool trend_filter_is_strong(const TrendFilter *f) {
    return f->adx >= f->threshold;
}

bool trend_filter_blocks_trade(const TrendFilter *f) {
    return !trend_filter_is_strong(f);
}

void trend_filter_reset(TrendFilter *f) {
    f->adx = 0.0;
}
