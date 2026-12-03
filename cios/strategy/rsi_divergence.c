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
#include <stdint.h>
#include <stdbool.h>

typedef struct {
    double price;
    double rsi;
} RsiPoint;

typedef struct {
    bool bullish;
    bool bearish;
} RsiDivergence;

static double rsi_calc(const double *closes, size_t n, size_t period) {
    if (n < period + 1) return 50.0;
    double gain = 0.0, loss = 0.0;
    for (size_t i = n - period; i < n; i++) {
        double diff = closes[i] - closes[i - 1];
        if (diff > 0) gain += diff;
        else loss -= diff;
    }
    if (loss == 0.0) return 100.0;
    double rs = (gain / period) / (loss / period);
    return 100.0 - (100.0 / (1.0 + rs));
}

RsiDivergence rsi_divergence_detect(const RsiPoint *data, size_t n, size_t lookback) {
    RsiDivergence result = {false, false};
    if (n < lookback * 2) return result;

    size_t idx1 = n - lookback;
    size_t idx2 = n - 1;

    if (data[idx1].price < data[idx2].price && data[idx1].rsi > data[idx2].rsi) {
        result.bullish = true;
    } else if (data[idx1].price > data[idx2].price && data[idx1].rsi < data[idx2].rsi) {
        result.bearish = true;
    }

    return result;
}

bool rsi_filter_active(const RsiPoint *data, size_t n, size_t lookback, double rsi_period) {
    (void)rsi_period;
    RsiDivergence div = rsi_divergence_detect(data, n, lookback);
    return div.bullish || div.bearish;
}
