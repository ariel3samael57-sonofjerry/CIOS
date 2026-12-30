#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double adx;
    double plus_di;
    double minus_di;
} TrendState;

static double max(double a, double b) { return a > b ? a : b; }
static double min(double a, double b) { return a < b ? a : b; }

TrendState compute_trend(const double *high, const double *low, const double *close, int n) {
    if (n < 14) return (TrendState){0.0, 0.0, 0.0};
    
    double tr_sum = 0.0, plus_dm_sum = 0.0, minus_dm_sum = 0.0;
    for (int i = 1; i < 14; i++) {
        double tr = max(high[i] - low[i], max(abs(high[i] - close[i-1]), abs(low[i] - close[i-1])));
        double plus_dm = (high[i] - high[i-1]) > (low[i-1] - low[i]) ? (high[i] - high[i-1]) : 0.0;
        double minus_dm = (low[i-1] - low[i]) > (high[i] - high[i-1]) ? (low[i-1] - low[i]) : 0.0;
        tr_sum += tr;
        plus_dm_sum += plus_dm;
        minus_dm_sum += minus_dm;
    }
    
    double adx = 0.0;
    double prev_adx = 0.0;
    for (int i = 14; i < n; i++) {
        double tr = max(high[i] - low[i], max(abs(high[i] - close[i-1]), abs(low[i] - close[i-1])));
        double plus_dm = (high[i] - high[i-1]) > (low[i-1] - low[i]) ? (high[i] - high[i-1]) : 0.0;
        double minus_dm = (low[i-1] - low[i]) > (high[i] - high[i-1]) ? (low[i-1] - low[i]) : 0.0;
        
        tr_sum = tr_sum - (tr_sum / 14.0) + tr;
        plus_dm_sum = plus_dm_sum - (plus_dm_sum / 14.0) + plus_dm;
        minus_dm_sum = minus_dm_sum - (minus_dm_sum / 14.0) + minus_dm;
        
        double plus_di = (plus_dm_sum / tr_sum) * 100.0;
        double minus_di = (minus_dm_sum / tr_sum) * 100.0;
        double dx = (abs(plus_di - minus_di) / (plus_di + minus_di)) * 100.0;
        
        if (i == 14) {
            adx = dx;
        } else {
            adx = (prev_adx * 13.0 + dx) / 14.0;
        }
        prev_adx = adx;
    }
    
    double plus_di = (plus_dm_sum / tr_sum) * 100.0;
    double minus_di = (minus_dm_sum / tr_sum) * 100.0;
    return (TrendState){adx, plus_di, minus_di};
}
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
