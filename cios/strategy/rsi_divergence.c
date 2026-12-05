#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double price;
    int64_t ts;
} Bar;

typedef struct {
    int64_t ts;
    bool bullish;
} Divergence;

static double rsi_calc(const Bar *bars, size_t n, int period) {
    if (n < (size_t)period + 1) return 50.0;
    double gain = 0.0, loss = 0.0;
    for (int i = n - period; i < n; i++) {
        double diff = bars[i].price - bars[i-1].price;
        if (diff > 0) gain += diff; else loss -= diff;
    }
    if (loss == 0.0) return 100.0;
    double rs = gain / loss;
    return 100.0 - (100.0 / (1.0 + rs));
}

int detect_divergences(const Bar *bars, size_t n, int period, Divergence *out, int max_out) {
    int count = 0;
    if (n < 2 * period) return 0;
    
    double rsi_prev = rsi_calc(bars, n - period, period);
    double price_prev = bars[n - period].price;
    
    for (size_t i = period + 1; i < n && count < max_out; i++) {
        double rsi_curr = rsi_calc(bars, i + 1, period);
        double price_curr = bars[i].price;
        
        if (price_curr < price_prev && rsi_curr > rsi_prev) {
            out[count].ts = bars[i].ts;
            out[count].bullish = true;
            count++;
        } else if (price_curr > price_prev && rsi_curr < rsi_prev) {
            out[count].ts = bars[i].ts;
            out[count].bullish = false;
            count++;
        }
        
        rsi_prev = rsi_curr;
        price_prev = price_curr;
    }
    return count;
}
