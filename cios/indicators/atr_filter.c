#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double high;
    double low;
    double close;
} OHLC;

bool atr_filter_active(const OHLC *bars, size_t n, size_t period, double threshold) {
    if (n < period || period == 0) return false;
    
    double tr_sum = 0.0;
    for (size_t i = n - period; i < n; i++) {
        double tr;
        if (i == 0) {
            tr = bars[i].high - bars[i].low;
        } else {
            double hl = bars[i].high - bars[i].low;
            double hc = bars[i].high - bars[i-1].close;
            double lc = bars[i].low - bars[i-1].close;
            tr = (hl > hc ? hl : hc);
            if (lc > tr) tr = lc;
        }
        tr_sum += tr;
    }
    
    double atr = tr_sum / (double)period;
    double avg_close = 0.0;
    for (size_t i = n - period; i < n; i++) {
        avg_close += bars[i].close;
    }
    avg_close /= (double)period;
    
    if (avg_close == 0.0) return false;
    
    double volatility_ratio = atr / avg_close;
    return volatility_ratio >= threshold;
}

bool atr_filter_select(const OHLC *bars, size_t n, size_t period, double threshold) {
    if (n < period || period == 0) return false;
    return atr_filter_active(bars, n, period, threshold);
}
